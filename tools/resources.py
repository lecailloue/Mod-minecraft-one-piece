#!/usr/bin/env python3
"""Genere les textures et les fichiers JSON du mod (a relancer apres modification)."""
import json
import math
import random

import world
import skillgui
import skillicons
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"
ASSETS = ROOT / "assets/onepiecemod"
DATA = ROOT / "data"
NS = "onepiecemod"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fruit_texture():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cx, cy = 7.5, 9.0
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, (y - cy) * 1.05)
            if d > 6.3:
                continue
            if d > 5.3:
                color = (96, 20, 44, 255)
            else:
                swirl = math.sin(math.atan2(y - cy, x - cx) * 2 + d * 1.7)
                color = (246, 214, 92, 255) if swirl > 0.45 else (214, 52, 82, 255)
                if math.hypot(x - 5, y - 6.5) < 1.6:
                    color = tuple(min(255, c + 45) for c in color[:3]) + (255,)
            img.putpixel((x, y), color)
    # fentes : le fruit est en morceaux
    for x in range(2, 14):
        if img.getpixel((x, 8 + (x > 7)))[3]:
            img.putpixel((x, 8 + (x > 7)), (96, 20, 44, 255))
    for x, y, c in [(7, 2, (92, 62, 30)), (8, 1, (92, 62, 30)), (8, 2, (92, 62, 30)),
                    (9, 1, (74, 150, 62)), (10, 1, (74, 150, 62)), (10, 0, (108, 184, 84)), (11, 0, (108, 184, 84))]:
        img.putpixel((x, y), c + (255,))
    path = ASSETS / "textures/item/bara_bara_fruit.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def save(img, name):
    path = ASSETS / f"textures/{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def mochi_textures():
    rng = random.Random(11)
    for name, base, light in (("block/mochi_block", (240, 232, 214), (255, 251, 240)),
                              ("block/mochi_haki_block", (34, 26, 40), (104, 62, 128))):
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                v = rng.randint(-5, 5)
                img.putpixel((x, y), tuple(max(0, min(255, c + v)) for c in base) + (255,))
        for _ in range(10):
            x, y = rng.randrange(14), rng.randrange(15)
            img.putpixel((x, y), light + (255,))
            img.putpixel((x + 1, y), light + (255,))
        save(img, name)
    # le fruit : rond, couleur creme, avec des tourbillons et une coulure
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cx, cy = 7.5, 9.0
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, (y - cy) * 1.05)
            if d > 6.3:
                continue
            if d > 5.3:
                color = (146, 112, 88)
            else:
                swirl = math.sin(math.atan2(y - cy, x - cx) * 3 - d * 1.5)
                color = (212, 182, 146) if swirl > 0.55 else (246, 237, 216)
                if math.hypot(x - 5, y - 6.5) < 1.6:
                    color = (255, 253, 246)
            img.putpixel((x, y), color + (255,))
    for x, y, c in [(12, 12, (246, 237, 216)), (12, 13, (246, 237, 216)), (12, 14, (146, 112, 88)),
                    (7, 2, (92, 62, 30)), (8, 1, (92, 62, 30)), (8, 2, (92, 62, 30)),
                    (9, 1, (74, 150, 62)), (10, 1, (74, 150, 62)), (10, 0, (108, 184, 84)), (11, 0, (108, 184, 84))]:
        img.putpixel((x, y), c + (255,))
    save(img, "item/mochi_mochi_fruit")


def round_fruit(name, rim, base, accent, swirls, extra=()):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cx, cy = 7.5, 9.0
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, (y - cy) * 1.05)
            if d > 6.3:
                continue
            if d > 5.3:
                color = rim
            else:
                color = accent if math.sin(math.atan2(y - cy, x - cx) * swirls + d * 1.6) > 0.5 else base
                if math.hypot(x - 5, y - 6.5) < 1.6:
                    color = tuple(min(255, c + 45) for c in color)
            img.putpixel((x, y), color + (255,))
    for x, y, c in [(7, 2, (92, 62, 30)), (8, 1, (92, 62, 30)), (8, 2, (92, 62, 30)),
                    (9, 1, (74, 150, 62)), (10, 1, (74, 150, 62)), (10, 0, (108, 184, 84)), (11, 0, (108, 184, 84))] + list(extra):
        img.putpixel((x, y), c + (255,))
    save(img, "item/" + name)


def moon_sword():
    """L'epee croissant de lune : une lame en forme de lune, tenue par une poignee doree."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ax, ay, ar, bx, by, br = 9.4, 6.4, 6.9, 6.0, 9.2, 6.2
    blade = {}
    for y in range(16):
        for x in range(16):
            if math.hypot(x - ax, y - ay) <= ar and math.hypot(x - bx, y - by) > br:
                blade[(x, y)] = True
    for (x, y) in blade:
        edge = any((x + dx, y + dy) not in blade for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        inner = math.hypot(x - bx, y - by) < br + 1.6
        color = (34, 40, 104) if edge else (236, 244, 255) if inner else (150, 178, 244)
        img.putpixel((x, y), color + (255,))
    # la poignee droite, de bas en gauche jusqu'au milieu de la lame, avec sa garde doree
    for i in range(10):
        c = (60, 38, 92) if i < 3 else (96, 66, 140) if i < 6 else (226, 178, 64)
        img.putpixel((i, 15 - i), c + (255,))
        if 3 <= i <= 6:
            img.putpixel((i, 16 - i), c + (255,)) if 0 <= 16 - i < 16 else None
    for x, y, c in [(3, 10, (226, 178, 64)), (5, 12, (226, 178, 64)), (2, 9, (170, 120, 30)), (6, 13, (170, 120, 30)),
                    (4, 11, (255, 226, 120)), (0, 15, (110, 200, 255)), (1, 15, (60, 120, 220)), (0, 14, (60, 120, 220))]:
        img.putpixel((x, y), c + (255,))
    for x, y in ((11, 2), (12, 3), (8, 5)):
        img.putpixel((x, y), (255, 255, 255, 255))
    save(img, "item/moon_sword")


def new_textures():
    round_fruit("tsuki_tsuki_fruit", (26, 30, 84), (84, 100, 190), (238, 244, 255), 4, [(3, 6, (255, 244, 190)), (12, 11, (255, 244, 190))])
    moon_sword()
    round_fruit("hana_hana_fruit", (120, 40, 104), (232, 120, 176), (255, 200, 224), 5,
                [(2, 3, (255, 176, 208)), (3, 2, (255, 214, 232)), (13, 4, (255, 176, 208))])
    round_fruit("jiki_jiki_fruit", (48, 20, 24), (132, 36, 44), (168, 172, 184), 2,
                [(1, 6, (184, 190, 204)), (14, 11, (184, 190, 204))])
    rng = random.Random(5)
    for name, base, rivet in (("block/scrap_block", (158, 164, 174), (216, 222, 232)),
                              ("block/scrap_dark_block", (74, 70, 78), (150, 112, 84))):
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                v = rng.randint(-14, 14) - (26 if x in (0, 15) or y in (0, 15) or y == 8 else 0)
                img.putpixel((x, y), tuple(max(0, min(255, c + v)) for c in base) + (255,))
        for x, y in ((2, 2), (13, 2), (2, 13), (13, 13), (7, 6), (9, 11)):
            img.putpixel((x, y), rivet + (255,))
        save(img, name)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            edge = min(x, y, 15 - x, 15 - y)
            img.putpixel((x, y), (255, 244, 255, 255) if edge > 4 else (214, 120, 255, 255) if edge > 1 else (150, 56, 220, 255))
    save(img, "block/magnet_beam_block")


def yami_textures():
    round_fruit("yami_yami_fruit", (14, 8, 22), (50, 28, 72), (132, 72, 176), 4,
                [(2, 13, (50, 28, 72)), (13, 13, (50, 28, 72)), (1, 5, (132, 72, 176))])
    rng = random.Random(13)
    for name, base, spark in (("block/dark_block", (14, 9, 20), (74, 34, 104)),
                              ("block/dark_glow_block", (92, 44, 132), (178, 112, 230))):
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                v = rng.randint(-6, 6)
                img.putpixel((x, y), tuple(max(0, min(255, c + v)) for c in base) + (255,))
        for _ in range(9):
            img.putpixel((rng.randrange(16), rng.randrange(16)), spark + (255,))
        save(img, name)


def supa_textures():
    round_fruit("supa_supa_fruit", (44, 50, 62), (126, 136, 152), (214, 222, 234), 6,
                [(2, 12, (214, 222, 234)), (13, 5, (214, 222, 234)), (1, 13, (126, 136, 152))])
    rng = random.Random(21)
    for name, base, shine in (("block/blade_block", (148, 158, 174), (196, 206, 220)),
                              ("block/blade_edge_block", (222, 232, 244), (255, 255, 255))):
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                color = shine if (x + y) % 9 == 0 else base
                v = rng.randint(-5, 5)
                img.putpixel((x, y), tuple(max(0, min(255, c + v)) for c in color) + (255,))
        save(img, name)
    skin = Image.new("RGBA", (64, 64))
    for y in range(64):
        row = rng.randint(-14, 14)
        for x in range(64):
            # les joints sombres separent la tete, le torse, les bras et les jambes
            v = row + rng.randint(-6, 6) + (60 if (x * 2 + y) % 23 < 2 else 0) - (34 if x % 4 == 0 or y % 4 == 0 else 0)
            skin.putpixel((x, y), tuple(max(0, min(255, c + v)) for c in (122, 132, 150)) + (255,))
    save(skin, "entity/steel_skin")


def zushi_textures():
    round_fruit("zushi_zushi_fruit", (30, 20, 62), (74, 56, 140), (158, 136, 232), 3,
                [(2, 14, (90, 86, 100)), (13, 14, (90, 86, 100)), (7, 15, (90, 86, 100))])


def soru_textures():
    round_fruit("soru_soru_fruit", (80, 24, 50), (196, 64, 112), (255, 176, 200), 4,
                [(1, 12, (188, 220, 255)), (14, 7, (188, 220, 255)), (2, 4, (230, 244, 255))])


def gura_textures():
    round_fruit("gura_gura_fruit", (36, 66, 92), (140, 194, 220), (236, 250, 255), 3,
                [(1, 5, (236, 250, 255)), (2, 6, (190, 232, 255)), (14, 12, (236, 250, 255)), (13, 13, (190, 232, 255))])


def ito_textures():
    round_fruit("ito_ito_fruit", (112, 30, 70), (232, 92, 156), (255, 236, 246), 6,
                [(1, 4, (244, 248, 255)), (2, 5, (244, 248, 255)), (3, 6, (244, 248, 255)),
                 (14, 13, (244, 248, 255)), (13, 12, (244, 248, 255))])


def yomi_textures():
    round_fruit("yomi_yomi_fruit", (30, 92, 60), (122, 224, 138), (240, 255, 228), 5,
                [(5, 8, (16, 40, 24)), (6, 8, (16, 40, 24)), (10, 8, (16, 40, 24)), (11, 8, (16, 40, 24)),
                 (8, 10, (16, 40, 24)), (6, 12, (240, 255, 228)), (8, 12, (240, 255, 228)), (10, 12, (240, 255, 228))])


def _smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def skull_features(x, y, z):
    """Memes formules que SoulModel.java : (orbite, nez, ecart le plus faible a une orbite) pour une direction."""
    orbit, nearest = 0.0, 9.0
    for side in (1, -1):
        cx, cy, cz = side * 0.40, -0.06, 0.91
        length = math.sqrt(cx * cx + cy * cy + cz * cz)
        cx, cy, cz = cx / length, cy / length, cz / length
        flat = math.hypot(cz, cx)
        tx, tz = cz / flat, -cx / flat
        ux, uy, uz = cy * tz, cz * tx - cx * tz, -cy * tx
        a = (x - cx) * tx + (z - cz) * tz
        b = (x - cx) * ux + (y - cy) * uy + (z - cz) * uz - side * 0.35 * a
        if z <= 0:
            continue
        e = math.hypot(a / 0.29, b / (0.19 if b > 0 else 0.25))
        nearest = min(nearest, e)
        orbit = max(orbit, _smooth(1.15, 0.6, e))
    nose = 0.0
    if z > 0:
        b = y + 0.40
        half = 0.105 * (0.13 - b) / 0.22
        nose = _smooth(-0.015, 0.02, half - abs(x)) * _smooth(-0.10, -0.06, b) * _smooth(0.13, 0.09, b)
        nose *= 1 - 0.6 * _smooth(0.02, 0.0, abs(x)) * _smooth(-0.02, -0.07, b)
    return orbit, nose, nearest


def soul_skull_texture():
    """La peau du crane de l'ame : os vert pale, orbites et nez creux, felures."""
    width, height = 384, 256
    rng = random.Random(23)
    img = Image.new("RGBA", (width, height))

    def mix(a, b, k):
        return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))

    for py in range(height):
        lat = -math.pi / 2 + math.pi * (py + 0.5) / height
        for px in range(width):
            lon = -2 * math.pi * (px + 0.5) / width
            x, y, z = math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)
            orbit, nose, e = skull_features(x, y, z)
            color = mix((232, 255, 214), (166, 222, 156), _smooth(-0.3, -0.85, y))
            for side in (1, -1):
                hollow = math.exp(-((x - side * 0.55) ** 2 + (y + 0.66) ** 2 + (z - 0.50) ** 2) / 0.035)
                temple = math.exp(-((x - side * 0.93) ** 2 + (y - 0.02) ** 2 + (z - 0.36) ** 2) / 0.06)
                cheek = math.exp(-((x - side * 0.70) ** 2 + (y + 0.36) ** 2 + (z - 0.62) ** 2) / 0.02)
                color = mix(color, (138, 208, 132), max(hollow, temple) * 0.85)
                color = mix(color, (248, 255, 236), cheek * 0.7)
            color = mix(color, (150, 212, 140), _smooth(1.55, 1.15, e) * _smooth(0.95, 1.15, e))
            color = mix(color, (16, 62, 34), orbit)
            color = mix(color, (3, 20, 10), _smooth(0.85, 0.25, e))
            color = mix(color, (12, 50, 28), nose)
            grain = rng.randint(-5, 5)
            img.putpixel((px, py), tuple(int(min(255, max(0, c + grain))) for c in color) + (255,))
    draw = ImageDraw.Draw(img)
    for crack in ([(0.690, 0.905), (0.712, 0.842), (0.698, 0.800), (0.722, 0.752), (0.716, 0.722)],
                  [(0.712, 0.842), (0.734, 0.826), (0.741, 0.800)],
                  [(0.815, 0.800), (0.797, 0.768), (0.806, 0.735)],
                  [(0.846, 0.470), (0.838, 0.420), (0.852, 0.385), (0.842, 0.345)]):
        draw.line([(u * width, v * height) for u, v in crack], fill=(54, 122, 68, 255), width=2)
    save(img, "entity/soul_skull")


def biscuit_textures():
    """La pate cuite des soldats, et le fruit."""
    rng = random.Random(31)
    img = Image.new("RGBA", (64, 64))
    noise = periodic_noise(64, (7, 7), rng)
    fine = periodic_noise(64, (23, 23), rng)
    for y in range(64):
        for x in range(64):
            k = 0.65 * noise[y][x] + 0.35 * fine[y][x]
            color = tuple(int(a + (b - a) * min(1, max(0, (k - 0.3) / 0.4)))
                          for a, b in zip((182, 112, 48), (240, 186, 102)))
            grain = rng.randint(-9, 9)
            img.putpixel((x, y), tuple(min(255, max(0, c + grain)) for c in color) + (255,))
    for _ in range(36):
        img.putpixel((rng.randrange(64), rng.randrange(64)), (252, 232, 190, 255))
    save(img, "entity/biscuit")
    round_fruit("bisu_bisu_fruit", (110, 64, 24), (212, 144, 66), (250, 214, 140), 0,
                [(5, 7, (110, 64, 24)), (10, 7, (110, 64, 24)), (8, 9, (110, 64, 24)), (5, 11, (110, 64, 24)),
                 (10, 11, (110, 64, 24))])


def element_textures():
    """Le feu, le magma et la glace des modeles 3D, et les trois fruits."""
    rng = random.Random(53)

    def ramp(stops, k):
        k = min(1, max(0, k))
        for (a, first), (b, second) in zip(stops, stops[1:]):
            if k <= b:
                return tuple(int(x + (y - x) * (k - a) / (b - a)) for x, y in zip(first, second))
        return stops[-1][1]

    soft = periodic_noise(64, (5, 5), rng)
    fine = periodic_noise(64, (13, 13), rng)
    fire = Image.new("RGBA", (64, 64))
    magma = Image.new("RGBA", (64, 64))
    ice = Image.new("RGBA", (64, 64))
    crack = periodic_noise(64, (7, 7), rng)
    for y in range(64):
        for x in range(64):
            k = 0.65 * soft[y][x] + 0.35 * fine[y][x]
            fire.putpixel((x, y), ramp([(0, (214, 40, 6)), (0.42, (255, 112, 10)), (0.6, (255, 182, 32)),
                                        (1, (255, 244, 160))], (k - 0.25) * 1.9) + (255,))
            # le magma : de la roche sombre traversee de veines en fusion
            vein = abs(crack[y][x] + 0.25 * (fine[y][x] - 0.5) - 0.5)
            magma.putpixel((x, y), ramp([(0, (255, 236, 120)), (0.035, (255, 130, 12)), (0.075, (190, 32, 6)),
                                         (0.13, (70, 16, 10)), (1, (34, 14, 14))], vein) + (255,))
            ice.putpixel((x, y), ramp([(0, (78, 150, 232)), (0.5, (150, 212, 250)), (1, (244, 253, 255))],
                                      (k - 0.25) * 1.9) + (226,))
    draw = ImageDraw.Draw(ice)
    for _ in range(14):
        x, y = rng.randrange(64), rng.randrange(64)
        draw.line((x, y, x + rng.randrange(-14, 15), y + rng.randrange(4, 18)), fill=(250, 255, 255, 235))
    save(fire, "entity/fire")
    save(magma, "entity/magma")
    save(ice, "entity/ice")
    # le sable de Crocodile : des grains et des strates
    sand = Image.new("RGBA", (64, 64))
    for y in range(64):
        for x in range(64):
            band = 0.5 + 0.5 * math.sin((y + 9 * soft[y][x]) * math.tau / 16)
            k = 0.45 * band + 0.35 * soft[y][x] + 0.2 * fine[y][x]
            colour = ramp([(0, (150, 108, 52)), (0.45, (206, 166, 92)), (0.75, (232, 201, 130)), (1, (250, 230, 172))], k)
            grit = rng.randrange(-14, 15)
            sand.putpixel((x, y), tuple(max(0, min(255, c + grit)) for c in colour) + (255,))
    save(sand, "entity/sand")
    round_fruit("mera_mera_fruit", (130, 24, 4), (232, 96, 12), (255, 190, 40), 5)
    round_fruit("hie_hie_fruit", (30, 80, 150), (116, 190, 238), (220, 244, 255), 4)
    round_fruit("magu_magu_fruit", (40, 10, 8), (96, 22, 14), (255, 120, 20), 7)
    round_fruit("goro_goro_fruit", (20, 50, 110), (70, 140, 220), (240, 250, 255), 9)
    round_fruit("pika_pika_fruit", (150, 100, 0), (250, 200, 30), (255, 250, 200), 6)
    round_fruit("ope_ope_fruit", (90, 10, 40), (196, 36, 84), (255, 190, 205), 8)
    round_fruit("suna_suna_fruit", (100, 68, 26), (190, 148, 76), (238, 212, 140), 5)
    round_fruit("yuki_yuki_fruit", (74, 112, 176), (192, 226, 250), (252, 255, 255), 3)


def periodic_noise(size, cells, rng):
    """Bruit lisse qui se repete sans couture : liste de lignes de valeurs entre 0 et 1."""
    grid = [[rng.random() for _ in range(cells[0])] for _ in range(cells[1])]
    out = []
    for y in range(size):
        fy = y * cells[1] / size
        iy, ty = int(fy), fy - int(fy)
        ty = ty * ty * (3 - 2 * ty)
        row = []
        for x in range(size):
            fx = x * cells[0] / size
            ix, tx = int(fx), fx - int(fx)
            tx = tx * tx * (3 - 2 * tx)
            a = grid[iy % cells[1]][ix % cells[0]]
            b = grid[iy % cells[1]][(ix + 1) % cells[0]]
            c = grid[(iy + 1) % cells[1]][ix % cells[0]]
            d = grid[(iy + 1) % cells[1]][(ix + 1) % cells[0]]
            row.append((a + (b - a) * tx) * (1 - ty) + (c + (d - c) * tx) * ty)
        out.append(row)
    return out


def meteor_textures():
    """Roche, fissures incandescentes et flammes du modele 3D des meteorites."""
    size = 256
    rng = random.Random(33)
    layers = [(periodic_noise(size, (n, n), rng), w) for n, w in ((4, .4), (11, .28), (29, .2), (83, .12))]
    warp_x = periodic_noise(size, (13, 13), rng)
    warp_y = periodic_noise(size, (13, 13), rng)
    heat = periodic_noise(size, (5, 5), rng)

    # distance aux frontieres de cellules : un reseau de fissures
    cells = 7
    seeds = {(i, j): ((i + rng.random()) * size / cells, (j + rng.random()) * size / cells)
             for i in range(cells) for j in range(cells)}

    def crack(px, py):
        ci, cj = int(px * cells // size), int(py * cells // size)
        first = second = 1e9
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                sx, sy = seeds[((ci + di) % cells, (cj + dj) % cells)]
                sx += (ci + di - (ci + di) % cells) * size / cells
                sy += (cj + dj - (cj + dj) % cells) * size / cells
                d = math.hypot(px - sx, py - sy)
                if d < first:
                    first, second = d, first
                elif d < second:
                    second = d
        return second - first

    rock = Image.new("RGBA", (size, size))
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 255))
    for y in range(size):
        for x in range(size):
            v = sum(layer[y][x] * w for layer, w in layers)
            v = max(0.0, min(1.0, (v - 0.5) * 1.9 + 0.5))
            color = [34 + v * 98, 29 + v * 84, 27 + v * 74]
            color[0] += (warp_x[y][x] - 0.5) * 26
            grain = rng.randint(-11, 11)
            color = [c + grain for c in color]
            w = crack(x + (warp_x[y][x] - 0.5) * 26, y + (warp_y[y][x] - 0.5) * 26)
            strength = max(0.0, min(1.0, (heat[y][x] - 0.38) * 3))
            if w < 3.5:
                # fissures bien noires la ou ca brule, discretes ailleurs
                color = [c * (1 - (0.7 - 0.2 * w) * (0.2 + 0.8 * strength)) for c in color]
            rock.putpixel((x, y), tuple(int(max(0, min(255, c))) for c in color) + (255,))
            line = max(0.0, 1 - w / 3.2) * strength
            halo = max(0.0, 1 - w / 11) * strength * 0.35
            red = min(255, int(255 * line + 190 * halo))
            green = int(150 * line * line + 90 * line + 30 * halo)
            blue = int(90 * line ** 3)
            glow.putpixel((x, y), (red, min(255, green), blue, 255))

    # petits impacts : un creux sombre borde d'un reflet
    for _ in range(170):
        cx, cy, radius = rng.randrange(size), rng.randrange(size), rng.choice((2, 2, 3, 3, 4, 6))
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                d = math.hypot(dx, dy) / radius
                if d > 1:
                    continue
                pos = ((cx + dx) % size, (cy + dy) % size)
                factor = 1.35 if d > 0.65 and dy > 0 else 0.62 + 0.3 * d
                pixel = rock.getpixel(pos)
                rock.putpixel(pos, tuple(min(255, int(c * factor)) for c in pixel[:3]) + (255,))
    save(rock, "entity/meteor")
    save(glow, "entity/meteor_glow")

    flame = Image.new("RGBA", (128, 128))
    wide = periodic_noise(128, (9, 4), rng)
    thin = periodic_noise(128, (23, 9), rng)
    for y in range(128):
        for x in range(128):
            v = wide[y][x] * 0.65 + thin[y][x] * 0.35
            level = int(255 * max(0.0, min(1.0, (v - 0.28) * 2.1)))
            flame.putpixel((x, y), (255, 255, 255, level))
    save(flame, "entity/meteor_flame")


def blade_arm_textures():
    """L'avant-bras d'acier de Mr. 1 : metal clair raye en biais ; sur le bras, bord ondule contre la peau."""
    size = 64

    def steel(x, y):
        # des rayures bleues en biais, fines en haut et plus larges vers la main
        if (x * 1.0 + y * 0.55) % 21.33 < 2 + 6.5 * y / size:
            return (96, 116, 168, 255)
        if (x * 1.0 + y * 0.55) % 21.33 > 18.5:
            return (255, 255, 255, 255)
        return (214, 226, 242, 255)

    plain = Image.new("RGBA", (size, size))
    arm = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    for x in range(size):
        turn = 2 * math.pi * x / size
        edge = 9 + 5.5 * math.sin(2 * turn) + 2.5 * math.sin(3 * turn + 1)
        for y in range(size):
            plain.putpixel((x, y), steel(x, y))
            if y >= edge:
                arm.putpixel((x, y), (52, 40, 62, 255) if y < edge + 2.6 else steel(x, y))
    save(plain, "entity/blade_steel")
    save(arm, "entity/blade_arm")


def gold_textures():
    """La coque et le plancher de l'arche d'or : des plaques, des joints et des rivets."""
    rng = random.Random("maxim")

    def tone(base, k):
        return tuple(max(0, min(255, int(c * k))) for c in base) + (255,)

    hull = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            shift = 8 if (y // 8) % 2 else 0
            seam = y % 8 == 0 or (x + shift) % 16 == 0
            k = 0.62 if seam else 1.08 if y % 8 == 1 else 0.9 if y % 8 == 7 else 0.97 + rng.random() * 0.07
            if not seam and y % 8 in (2, 6) and (x + shift) % 16 in (2, 14):
                k = 1.25
            hull.putpixel((x, y), tone((255, 232, 168), k))
    save(hull, "entity/gold_hull")
    deck = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            seam = x % 8 == 0 or (y + (x // 8) * 11) % 16 == 0
            k = 0.66 if seam else 0.93 + rng.random() * 0.12
            deck.putpixel((x, y), tone((238, 174, 48), k))
    save(deck, "entity/gold_deck")


def plain_texture():
    """Texture unie des formes 3D dont la couleur vient du code."""
    save(Image.new("RGBA", (4, 4), (255, 255, 255, 255)), "entity/plain")


def kairoseki_texture():
    rng = random.Random(7)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = rng.randint(-10, 10)
            img.putpixel((x, y), (58 + v, 84 + v, 94 + v, 255))
    for _ in range(7):
        x, y = rng.randrange(16), rng.randrange(16)
        for _ in range(rng.randint(3, 7)):
            img.putpixel((x % 16, y % 16), (120, 176, 180, 255))
            x += rng.choice([-1, 0, 1])
            y += rng.choice([0, 1])
    path = ASSETS / "textures/block/kairoseki_block.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


LANG = {
    "item.onepiecemod.bara_bara_fruit": ("Bara Bara no Mi", "Bara Bara no Mi"),
    "block.onepiecemod.kairoseki_block": ("Bloc de granit marin", "Seastone Block"),
    "entity.onepiecemod.part": ("Morceau détaché", "Detached Part"),
    "entity.onepiecemod.sea_bone_eel": ("Anguille squelette des abysses", "Abyssal Bone Eel"),
    "entity.onepiecemod.sea_swordfish": ("Espadon géant", "Giant Swordfish"),
    "entity.onepiecemod.sea_ribbonfish": ("Poisson ruban", "Giant Oarfish"),
    "entity.onepiecemod.sea_cloud_dragon": ("Dragon serpent des nuages", "Cloud Serpent Dragon"),
    "entity.onepiecemod.sea_moray": ("Murène géante", "Giant Moray"),
    "entity.onepiecemod.sea_hammer_shark": ("Requin-marteau fantôme", "Phantom Hammerhead"),
    "entity.onepiecemod.sea_ice_serpent": ("Serpent de glace", "Ice Serpent"),
    "entity.onepiecemod.fish_tuna": ("Thon", "Tuna"),
    "item.onepiecemod.fish_tuna_spawn_egg": ("Œuf : thon", "Tuna Spawn Egg"),
    "entity.onepiecemod.fish_octopus": ("Pieuvre", "Octopus"),
    "item.onepiecemod.fish_octopus_spawn_egg": ("Œuf : pieuvre", "Octopus Spawn Egg"),
    "entity.onepiecemod.fish_dolphin": ("Dauphin", "Dolphin"),
    "item.onepiecemod.fish_dolphin_spawn_egg": ("Œuf : dauphin", "Dolphin Spawn Egg"),
    "entity.onepiecemod.fish_eel": ("Anguille", "Eel"),
    "item.onepiecemod.fish_eel_spawn_egg": ("Œuf : anguille", "Eel Spawn Egg"),
    "entity.onepiecemod.fish_ray": ("Raie", "Stingray"),
    "item.onepiecemod.fish_ray_spawn_egg": ("Œuf : raie", "Stingray Spawn Egg"),
    "entity.onepiecemod.fish_common": ("Poisson commun", "Common Fish"),
    "item.onepiecemod.fish_common_spawn_egg": ("Œuf : poisson commun", "Common Fish Spawn Egg"),
    "entity.onepiecemod.fish_lobster": ("Homard", "Lobster"),
    "item.onepiecemod.fish_lobster_spawn_egg": ("Œuf : homard", "Lobster Spawn Egg"),
    "entity.onepiecemod.fish_clown": ("Poisson clown", "Clownfish"),
    "item.onepiecemod.fish_clown_spawn_egg": ("Œuf : poisson clown", "Clownfish Spawn Egg"),
    "entity.onepiecemod.fish_shark": ("Requin", "Shark"),
    "item.onepiecemod.fish_shark_spawn_egg": ("Œuf : requin", "Shark Spawn Egg"),
    "entity.onepiecemod.fish_moray": ("Murène", "Moray Eel"),
    "item.onepiecemod.fish_moray_spawn_egg": ("Œuf : murène", "Moray Eel Spawn Egg"),
    "entity.onepiecemod.fish_jelly_moon": ("Méduse lune", "Moon Jellyfish"),
    "item.onepiecemod.fish_jelly_moon_spawn_egg": ("Œuf : méduse lune", "Moon Jellyfish Spawn Egg"),
    "entity.onepiecemod.fish_jelly_bell": ("Méduse à cloche verte", "Green Bell Jellyfish"),
    "item.onepiecemod.fish_jelly_bell_spawn_egg": ("Œuf : méduse à cloche verte", "Green Bell Jellyfish Spawn Egg"),
    "entity.onepiecemod.fish_jelly_lantern": ("Méduse lanterne", "Lantern Jellyfish"),
    "item.onepiecemod.fish_jelly_lantern_spawn_egg": ("Œuf : méduse lanterne", "Lantern Jellyfish Spawn Egg"),
    "entity.onepiecemod.fish_crab_red": ("Crabe rouge", "Red Crab"),
    "item.onepiecemod.fish_crab_red_spawn_egg": ("Œuf : crabe rouge", "Red Crab Spawn Egg"),
    "entity.onepiecemod.fish_crab_spider": ("Crabe araignée", "Spider Crab"),
    "item.onepiecemod.fish_crab_spider_spawn_egg": ("Œuf : crabe araignée", "Spider Crab Spawn Egg"),
    "entity.onepiecemod.fish_puffer": ("Poisson-globe", "Pufferfish"),
    "item.onepiecemod.fish_puffer_spawn_egg": ("Œuf : poisson-globe", "Pufferfish Spawn Egg"),
    "entity.onepiecemod.fish_manta": ("Raie manta", "Manta Ray"),
    "item.onepiecemod.fish_manta_spawn_egg": ("Œuf : raie manta", "Manta Ray Spawn Egg"),
    "entity.onepiecemod.fish_arapaima": ("Arapaïma", "Arapaima"),
    "item.onepiecemod.fish_arapaima_spawn_egg": ("Œuf : arapaïma", "Arapaima Spawn Egg"),
    "entity.onepiecemod.fish_seahorse": ("Hippocampe", "Seahorse"),
    "item.onepiecemod.fish_seahorse_spawn_egg": ("Œuf : hippocampe", "Seahorse Spawn Egg"),
    "entity.onepiecemod.fish_starfish": ("Étoile de mer", "Starfish"),
    "item.onepiecemod.fish_starfish_spawn_egg": ("Œuf : étoile de mer", "Starfish Spawn Egg"),
    "entity.onepiecemod.fish_sunfish": ("Poisson-lune", "Sunfish"),
    "item.onepiecemod.fish_sunfish_spawn_egg": ("Œuf : poisson-lune", "Sunfish Spawn Egg"),
    "entity.onepiecemod.fish_angler": ("Baudroie abyssale", "Anglerfish"),
    "item.onepiecemod.fish_angler_spawn_egg": ("Œuf : baudroie abyssale", "Anglerfish Spawn Egg"),
    "entity.onepiecemod.fish_angel": ("Poisson-ange", "Angelfish"),
    "item.onepiecemod.fish_angel_spawn_egg": ("Œuf : poisson-ange", "Angelfish Spawn Egg"),
    "entity.onepiecemod.fish_tang": ("Poisson-chirurgien bleu", "Blue Tang"),
    "item.onepiecemod.fish_tang_spawn_egg": ("Œuf : poisson-chirurgien bleu", "Blue Tang Spawn Egg"),
    "entity.onepiecemod.sea_kraken": ("Kraken géant", "Giant Kraken"),
    "item.onepiecemod.sea_kraken_spawn_egg": ("Œuf : kraken géant", "Giant Kraken Spawn Egg"),
    "entity.onepiecemod.fish_pelican": ("Poisson pélican", "Pelican Eel"),
    "item.onepiecemod.fish_pelican_spawn_egg": ("Œuf : poisson pélican", "Pelican Eel Spawn Egg"),
    "item.onepiecemod.sea_bone_eel_spawn_egg": ("Œuf : anguille squelette des abysses", "Abyssal Bone Eel Spawn Egg"),
    "item.onepiecemod.sea_swordfish_spawn_egg": ("Œuf : espadon géant", "Giant Swordfish Spawn Egg"),
    "item.onepiecemod.sea_ribbonfish_spawn_egg": ("Œuf : poisson ruban", "Giant Oarfish Spawn Egg"),
    "item.onepiecemod.sea_cloud_dragon_spawn_egg": ("Œuf : dragon serpent des nuages", "Cloud Serpent Dragon Spawn Egg"),
    "item.onepiecemod.sea_moray_spawn_egg": ("Œuf : murène géante", "Giant Moray Spawn Egg"),
    "item.onepiecemod.sea_hammer_shark_spawn_egg": ("Œuf : requin-marteau fantôme", "Phantom Hammerhead Spawn Egg"),
    "item.onepiecemod.sea_ice_serpent_spawn_egg": ("Œuf : serpent de glace", "Ice Serpent Spawn Egg"),
    "itemGroup.onepiecemod": ("Mod One Piece", "One Piece Mod"),
    "item.onepiecemod.mochi_mochi_fruit": ("Mochi Mochi no Mi", "Mochi Mochi no Mi"),
    "block.onepiecemod.mochi_block": ("Mochi", "Mochi"),
    "block.onepiecemod.mochi_haki_block": ("Mochi durci", "Hardened Mochi"),
    "entity.onepiecemod.mochi": ("Mochi", "Mochi"),
    "onepiecemod.fruit.tooltip.bara": ("Fruit de la Fragmentation (Paramecia)", "Chop-Chop Fruit (Paramecia)"),
    "onepiecemod.fruit.tooltip.mochi": ("Fruit de Katakuri (Paramecia spécial)", "Katakuri's fruit (special Paramecia)"),
    "onepiecemod.fruit.eaten.bara": ("Vous avez mangé le Bara Bara no Mi ! Vous ne savez plus nager.", "You ate the Bara Bara no Mi! You can no longer swim."),
    "onepiecemod.fruit.eaten.mochi": ("Vous avez mangé le Mochi Mochi no Mi ! Vous ne savez plus nager.", "You ate the Mochi Mochi no Mi! You can no longer swim."),
    "onepiecemod.move.dos": ("Dos Fleur (saisie)", "Dos Fleur (grab)"),
    "onepiecemod.move.clutch": ("Seis Fleur : Clutch", "Seis Fleur: Clutch"),
    "onepiecemod.move.slap": ("Cien Fleur : Slap (gifles)", "Cien Fleur: Slap"),
    "onepiecemod.move.cien": ("Cien Fleur (champ de bras)", "Cien Fleur (field of arms)"),
    "onepiecemod.move.gigante": ("Gigantesco Mano (bras géant)", "Gigantesco Mano (giant arm)"),
    "onepiecemod.move.wing": ("Cien Fleur : Wing (voler)", "Cien Fleur: Wing (fly)"),
    "onepiecemod.move.ojos": ("Ojos Fleur (repérage)", "Ojos Fleur (spotting)"),
    "onepiecemod.move.repel": ("Repel (onde qui repousse)", "Repel"),
    "onepiecemod.move.attract": ("Attract (attirer le métal)", "Attract (pull metal)"),
    "onepiecemod.move.pistols": ("Punk Pistols (salve)", "Punk Pistols (salvo)"),
    "onepiecemod.move.gibson": ("Punk Gibson (bras géant)", "Punk Gibson (giant arm)"),
    "onepiecemod.move.corna": ("Punk Corna Dio (taureau)", "Punk Corna Dio (bull)"),
    "onepiecemod.move.rotten": ("Punk Rotten (armure)", "Punk Rotten (armor)"),
    "onepiecemod.move.damned": ("Damned Punk (canon)", "Damned Punk (railgun)"),
    "item.onepiecemod.hana_hana_fruit": ("Hana Hana no Mi", "Hana Hana no Mi"),
    "item.onepiecemod.jiki_jiki_fruit": ("Jiki Jiki no Mi", "Jiki Jiki no Mi"),
    "block.onepiecemod.scrap_block": ("Ferraille", "Scrap"),
    "block.onepiecemod.scrap_dark_block": ("Ferraille sombre", "Dark Scrap"),
    "block.onepiecemod.magnet_beam_block": ("Rayon magnétique", "Magnetic Beam"),
    "entity.onepiecemod.hana": ("Bras éclos", "Sprouted Arm"),
    "entity.onepiecemod.jiki": ("Ferraille", "Scrap"),
    "onepiecemod.no_target": ("Aucune cible en vue", "No target in sight"),
    "onepiecemod.fruit.tooltip.hana": ("Fruit de Nico Robin (Paramecia)", "Nico Robin's fruit (Paramecia)"),
    "onepiecemod.fruit.tooltip.jiki": ("Fruit d'Eustass Kidd (Paramecia)", "Eustass Kid's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.hana": ("Vous avez mangé le Hana Hana no Mi ! Vous ne savez plus nager.", "You ate the Hana Hana no Mi! You can no longer swim."),
    "onepiecemod.fruit.eaten.jiki": ("Vous avez mangé le Jiki Jiki no Mi ! Vous ne savez plus nager.", "You ate the Jiki Jiki no Mi! You can no longer swim."),
    "onepiecemod.menu.title.hana": ("Techniques du Hana Hana no Mi", "Hana Hana no Mi techniques"),
    "onepiecemod.menu.title.jiki": ("Techniques du Jiki Jiki no Mi", "Jiki Jiki no Mi techniques"),
    "item.onepiecemod.yami_yami_fruit": ("Yami Yami no Mi", "Yami Yami no Mi"),
    "block.onepiecemod.dark_block": ("Ténèbres", "Darkness"),
    "block.onepiecemod.dark_glow_block": ("Lueur des ténèbres", "Dark Glow"),
    "entity.onepiecemod.yami": ("Ténèbres", "Darkness"),
    "onepiecemod.fruit.tooltip.yami": ("Fruit de Barbe Noire (Logia)", "Blackbeard's fruit (Logia)"),
    "onepiecemod.fruit.eaten.yami": ("Vous avez mangé le Yami Yami no Mi ! Vous ne savez plus nager.", "You ate the Yami Yami no Mi! You can no longer swim."),
    "onepiecemod.menu.title.yami": ("Techniques du Yami Yami no Mi", "Yami Yami no Mi techniques"),
    "onepiecemod.move.kurouzu": ("Kurouzu (aspirer et annuler)", "Kurouzu (pull and nullify)"),
    "onepiecemod.move.blackhole": ("Black Hole (trou noir)", "Black Hole"),
    "onepiecemod.move.liberation": ("Liberation (tout recracher)", "Liberation"),
    "onepiecemod.move.absorb": ("Absorption (avaler les tirs)", "Absorption (swallow shots)"),
    "onepiecemod.move.darkfist": ("Poing des ténèbres", "Dark fist"),
    "onepiecemod.charge": ("Ténèbres : %s/%s avalés", "Darkness: %s/%s swallowed"),
    "onepiecemod.sealed": ("Les ténèbres annulent vos pouvoirs !", "Darkness nullifies your powers!"),
    "item.onepiecemod.supa_supa_fruit": ("Supa Supa no Mi", "Supa Supa no Mi"),
    "block.onepiecemod.blade_block": ("Lame", "Blade"),
    "block.onepiecemod.blade_edge_block": ("Tranchant", "Blade Edge"),
    "entity.onepiecemod.supa": ("Lames", "Blades"),
    "onepiecemod.fruit.tooltip.supa": ("Fruit de Mr. 1 (Paramecia)", "Mr. 1's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.supa": ("Vous avez mangé le Supa Supa no Mi ! Vous ne savez plus nager.", "You ate the Supa Supa no Mi! You can no longer swim."),
    "onepiecemod.menu.title.supa": ("Techniques du Supa Supa no Mi", "Supa Supa no Mi techniques"),
    "onepiecemod.move.sparclaw": ("Spar Claw (griffes)", "Spar Claw"),
    "onepiecemod.move.atomicspar": ("Atomic Spar (grand X)", "Atomic Spar (X slash)"),
    "onepiecemod.move.spiralhollow": ("Spiral Hollow (forets)", "Spiral Hollow (drills)"),
    "onepiecemod.move.atomicspurt": ("Atomic Spurt (patins)", "Atomic Spurt (skating)"),
    "onepiecemod.move.daisy": ("Sparkling Daisy (fleur de lames)", "Sparkling Daisy"),
    "onepiecemod.move.spider": ("Spider (corps d'acier)", "Spider (steel body)"),
    "item.onepiecemod.zushi_zushi_fruit": ("Zushi Zushi no Mi", "Zushi Zushi no Mi"),
    "entity.onepiecemod.zushi": ("Gravité", "Gravity"),
    "onepiecemod.fruit.tooltip.zushi": ("Fruit de Fujitora (Paramecia)", "Fujitora's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.zushi": ("Vous avez mangé le Zushi Zushi no Mi ! Vous ne savez plus nager.", "You ate the Zushi Zushi no Mi! You can no longer swim."),
    "onepiecemod.menu.title.zushi": ("Techniques du Zushi Zushi no Mi", "Zushi Zushi no Mi techniques"),
    "onepiecemod.move.jigoku": ("Jigoku Tabi (écraser au sol)", "Jigoku Tabi (crush)"),
    "onepiecemod.move.moko": ("Moko (vague de gravité)", "Moko (gravity wave)"),
    "onepiecemod.move.lift": ("Soulèvement (lever puis écraser)", "Lift and slam"),
    "onepiecemod.move.meteor": ("Météore", "Meteor"),
    "onepiecemod.move.rock": ("Rocher volant", "Flying rock"),
    "onepiecemod.move.giant": ("Météorite géante (maintenir)", "Giant meteorite (hold)"),
    "item.onepiecemod.soru_soru_fruit": ("Soru Soru no Mi", "Soru Soru no Mi"),
    "entity.onepiecemod.soru": ("Homie", "Homie"),
    "onepiecemod.fruit.tooltip.soru": ("Fruit de Big Mom (Paramecia)", "Big Mom's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.soru": ("Vous avez mangé le Soru Soru no Mi ! Vous ne savez plus nager.", "You ate the Soru Soru no Mi! You can no longer swim."),
    "onepiecemod.menu.title.soru": ("Âmes du Soru Soru no Mi (visez un bloc)", "Soru Soru no Mi souls (aim at a block)"),
    "onepiecemod.move.prometheus": ("Prométhée (boules de feu)", "Prometheus (fireballs)"),
    "onepiecemod.move.zeus": ("Zeus (foudre)", "Zeus (lightning)"),
    "onepiecemod.move.napoleon": ("Napoléon (lame)", "Napoleon (blade)"),
    "onepiecemod.move.guardian": ("Gardien (soin et défense)", "Guardian (heal and defend)"),
    "onepiecemod.move.recall": ("Reprendre les âmes", "Take souls back"),
    "onepiecemod.homie": ("%s : %s", "%s: %s"),
    "onepiecemod.no_block": ("Visez un bloc.", "Aim at a block."),
    "onepiecemod.trait.stone": ("pierre, dégâts +50 %%", "stone, damage +50%%"),
    "onepiecemod.trait.wood": ("bois, enracine", "wood, roots enemies"),
    "onepiecemod.trait.plant": ("plante, vous soigne en frappant", "plant, heals you on hit"),
    "onepiecemod.trait.sand": ("sable, aveugle", "sand, blinds"),
    "onepiecemod.trait.ice": ("glace, gèle", "ice, freezes"),
    "onepiecemod.trait.metal": ("métal, vous protège", "metal, protects you"),
    "onepiecemod.trait.fire": ("feu, enflamme", "fire, burns"),
    "onepiecemod.trait.tnt": ("TNT, attaques explosives", "TNT, explosive attacks"),
    "onepiecemod.trait.glass": ("verre, portée +50 %% et repérage", "glass, range +50%% and spotting"),
    "onepiecemod.trait.other": ("bloc souple, repousse fort", "soft block, strong knockback"),
    "item.onepiecemod.gura_gura_fruit": ("Gura Gura no Mi", "Gura Gura no Mi"),
    "entity.onepiecemod.gura": ("Séisme", "Quake"),
    "onepiecemod.fruit.tooltip.gura": ("Fruit de Barbe Blanche (Paramecia)", "Whitebeard's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.gura": ("Vous avez mangé le Gura Gura no Mi ! Vous ne savez plus nager.", "You ate the Gura Gura no Mi! You can no longer swim."),
    "onepiecemod.menu.title.gura": ("Techniques du Gura Gura no Mi", "Gura Gura no Mi techniques"),
    "onepiecemod.move.kaishin": ("Kaishin (coup de séisme)", "Kaishin (sea quake punch)"),
    "onepiecemod.move.fissure": ("Gekishin (crevasses)", "Gekishin (crevasses)"),
    "onepiecemod.move.quake": ("Jishin (grand tremblement)", "Jishin (great earthquake)"),
    "onepiecemod.move.tilt": ("Shima Yurashi (tsunami de terre)", "Shima Yurashi (earth tsunami)"),
    "onepiecemod.move.bubble": ("Kabutsuchi (bulle sismique)", "Kabutsuchi (quake bubble)"),
    "item.onepiecemod.ito_ito_fruit": ("Ito Ito no Mi", "Ito Ito no Mi"),
    "entity.onepiecemod.ito": ("Fil", "String"),
    "onepiecemod.fruit.tooltip.ito": ("Fruit de Doflamingo (Paramecia)", "Doflamingo's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.ito": ("Vous avez mangé le Ito Ito no Mi ! Vous ne savez plus nager.", "You ate the Ito Ito no Mi! You can no longer swim."),
    "onepiecemod.menu.title.ito": ("Techniques du Ito Ito no Mi", "Ito Ito no Mi techniques"),
    "onepiecemod.move.tamaito": ("Tama Ito (balles de fil)", "Tama Ito (string bullets)"),
    "onepiecemod.move.goshiki": ("Goshiki Ito (cinq fils tranchants)", "Goshiki Ito (five cutting strings)"),
    "onepiecemod.move.overheat": ("Overheat (lance brûlante)", "Overheat (burning spear)"),
    "onepiecemod.move.parasite": ("Parasite (marionnette)", "Parasite (puppet)"),
    "onepiecemod.move.birdcage": ("Torikago (cage géante)", "Torikago (birdcage)"),
    "onepiecemod.move.sew": ("Recoudre (soin)", "Stitch yourself (heal)"),
    "onepiecemod.move.swing": ("Fil volant (maintenir, ou touche G)", "String swing (hold, or G key)"),
    "key.onepiecemod.swing": ("Se balancer aux fils (Doflamingo)", "Swing on strings (Doflamingo)"),
    "item.onepiecemod.yomi_yomi_fruit": ("Yomi Yomi no Mi", "Yomi Yomi no Mi"),
    "entity.onepiecemod.yomi": ("Âme", "Soul"),
    "onepiecemod.fruit.tooltip.yomi": ("Fruit de Brook (Paramecia)", "Brook's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.yomi": ("Vous avez mangé le Yomi Yomi no Mi ! Vous ne savez plus nager.", "You ate the Yomi Yomi no Mi! You can no longer swim."),
    "onepiecemod.menu.title.yomi": ("Techniques du Yomi Yomi no Mi", "Yomi Yomi no Mi techniques"),
    "onepiecemod.move.hitodama": ("Hitodama (feux follets)", "Hitodama (will-o'-wisps)"),
    "onepiecemod.move.slash": ("Hanauta Sancho (coup glacé)", "Hanauta Sancho (freezing slash)"),
    "onepiecemod.move.lullaby": ("Nemuriuta (berceuse)", "Nemuriuta (lullaby)"),
    "onepiecemod.move.parade": ("Âme géante (terreur)", "Giant soul (terror)"),
    "onepiecemod.move.soul": ("Sortie de l'âme (relancer pour rentrer)", "Leave your body (use again to return)"),
    "onepiecemod.revived": ("Yohohoho ! Vous revenez d'entre les morts.", "Yohohoho! You return from the dead."),
    "onepiecemod.soul_time": ("Âme dehors : encore %s s", "Soul outside: %s s left"),
    "item.onepiecemod.bisu_bisu_fruit": ("Bisu Bisu no Mi", "Bisu Bisu no Mi"),
    "entity.onepiecemod.bisu": ("Biscuit", "Biscuit"),
    "entity.onepiecemod.biscuit_soldier": ("Soldat biscuit", "Biscuit soldier"),
    "onepiecemod.fruit.tooltip.bisu": ("Fruit de Cracker (Paramecia)", "Cracker's fruit (Paramecia)"),
    "onepiecemod.fruit.eaten.bisu": ("Vous avez mangé le Bisu Bisu no Mi ! Vous ne savez plus nager.", "You ate the Bisu Bisu no Mi! You can no longer swim."),
    "onepiecemod.menu.title.bisu": ("Techniques du Bisu Bisu no Mi", "Bisu Bisu no Mi techniques"),
    "onepiecemod.move.soldier": ("Soldat biscuit", "Biscuit soldier"),
    "onepiecemod.move.army": ("Armée de biscuits", "Biscuit army"),
    "onepiecemod.move.armor": ("Armure de biscuit", "Biscuit armour"),
    "onepiecemod.move.pretzel": ("Roll Pretzel (épée bretzel)", "Roll Pretzel"),
    "onepiecemod.move.discs": ("Disques de biscuit", "Cracker discs"),
    "onepiecemod.move.snack": ("Biscuits à croquer", "Snack biscuits"),
    "item.onepiecemod.mera_mera_fruit": ('Mera Mera no Mi', 'Mera Mera no Mi'),
    "entity.onepiecemod.mera": ('Mera', 'Mera'),
    "onepiecemod.fruit.tooltip.mera": ("Fruit d'Ace (Logia du feu)", "Ace's fruit (fire Logia)"),
    "onepiecemod.fruit.eaten.mera": ('Vous avez mangé le Mera Mera no Mi ! Vous ne savez plus nager.', 'You ate the Mera Mera no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.mera": ('Techniques du Mera Mera no Mi', 'Mera Mera no Mi techniques'),
    "onepiecemod.move.higan": ('Higan (balles de feu)', 'Fire Gun'),
    "onepiecemod.move.hiken": ('Hiken (poing de feu)', 'Fire Fist'),
    "onepiecemod.move.hotarubi": ('Hotarubi (lucioles)', 'Firefly Light'),
    "onepiecemod.move.hibashira": ('Enkai : pilier de feu', 'Flame Pillar'),
    "onepiecemod.move.entei": ('Entei (le soleil)', 'Flame Emperor'),
    "item.onepiecemod.hie_hie_fruit": ('Hie Hie no Mi', 'Hie Hie no Mi'),
    "entity.onepiecemod.hie": ('Hie', 'Hie'),
    "onepiecemod.fruit.tooltip.hie": ("Fruit d'Aokiji (Logia de la glace)", "Aokiji's fruit (ice Logia)"),
    "onepiecemod.fruit.eaten.hie": ('Vous avez mangé le Hie Hie no Mi ! Vous ne savez plus nager.', 'You ate the Hie Hie no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.hie": ('Techniques du Hie Hie no Mi', 'Hie Hie no Mi techniques'),
    "onepiecemod.move.partisan": ('Partisan (lances de glace)', 'Ice Partisan'),
    "onepiecemod.move.pheasant": ('Faisan de glace', 'Pheasant Beak'),
    "onepiecemod.move.ice_time": ('Ice Time (geler une cible)', 'Ice Time'),
    "onepiecemod.move.ice_age": ('Ice Age', 'Ice Age'),
    "item.onepiecemod.magu_magu_fruit": ('Magu Magu no Mi', 'Magu Magu no Mi'),
    "entity.onepiecemod.magu": ('Magu', 'Magu'),
    "onepiecemod.fruit.tooltip.magu": ("Fruit d'Akainu (Logia du magma)", "Akainu's fruit (magma Logia)"),
    "onepiecemod.fruit.eaten.magu": ('Vous avez mangé le Magu Magu no Mi ! Vous ne savez plus nager.', 'You ate the Magu Magu no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.magu": ('Techniques du Magu Magu no Mi', 'Magu Magu no Mi techniques'),
    "onepiecemod.move.daifunka": ('Daifunka (poing de magma)', 'Great Eruption'),
    "onepiecemod.move.meigo": ('Meigo', 'Dark Dog'),
    "onepiecemod.move.inugami": ('Inugami Guren (chien de magma)', 'Hellhound'),
    "onepiecemod.move.ryusei": ('Ryusei Kazan (pluie de magma)', 'Meteor Volcano'),
    "item.onepiecemod.goro_goro_fruit": ('Goro Goro no Mi', 'Goro Goro no Mi'),
    "entity.onepiecemod.goro": ('Goro', 'Goro'),
    "onepiecemod.fruit.tooltip.goro": ("Fruit d'Ener (Logia de la foudre)", "Enel's fruit (lightning Logia)"),
    "onepiecemod.fruit.eaten.goro": ('Vous avez mangé le Goro Goro no Mi ! Vous ne savez plus nager.', 'You ate the Goro Goro no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.goro": ('Techniques du Goro Goro no Mi', 'Goro Goro no Mi techniques'),
    "onepiecemod.move.kari": ('Kari (éclair sur le plus proche)', 'Strike the Nearest'),
    "onepiecemod.move.raikyu": ('Raikyu (rafale de boules)', 'Lightning Ball Volley'),
    "onepiecemod.move.hoden": ('Hoden (décharge autour de soi)', 'Discharge'),
    "onepiecemod.move.raiun": ('Raiun (petit nuage)', 'Thunder Cloud'),
    "onepiecemod.move.rairyu": ('Rairyu (dragon de foudre)', 'Lightning Dragon'),
    "onepiecemod.move.raigo": ('Raigo (sphère géante)', 'Raigo'),
    "onepiecemod.move.mamaragan": ('Mamaragan (grand orage)', 'Mamaragan'),
    "onepiecemod.move.maxim": ("Maxim (arche d'or)", 'Golden Ark'),
    "onepiecemod.move.kari.desc": ("Un éclair tombe du ciel sur l'ennemi le plus proche. Rapide, à utiliser sans cesse.", "A bolt falls from the sky on the nearest enemy. Fast, use it all the time."),
    "onepiecemod.move.raikyu.desc": ("Tu lances une rafale de petites boules de foudre qui filent droit devant toi.", "You fire a volley of small lightning balls straight ahead."),
    "onepiecemod.move.hoden.desc": ("La foudre jaillit de ton corps et frappe tout ce qui est à moins de 5 blocs.", "Lightning bursts from your body and hits everything within 5 blocks."),
    "onepiecemod.move.raiun.desc": ("Un petit nuage suit sa victime et la frappe 4 fois de suite.", "A small cloud follows its victim and strikes it 4 times in a row."),
    "onepiecemod.move.rairyu.desc": ("Une tête de dragon de foudre fond sur sa proie et la mord.", "A lightning dragon head dives at its prey and bites it."),
    "onepiecemod.move.raigo.desc": ("Tu t'élèves de 3 blocs et fais tomber du ciel une sphère d'énergie de 10 blocs.", "You rise 3 blocks and drop a 10-block sphere of energy from the sky."),
    "onepiecemod.move.mamaragan.desc": ("Un nuage de 10 blocs sur 10 déverse sa foudre sur la zone pendant 5 secondes.", "A 10 by 10 block cloud pours lightning over the area for 5 seconds."),
    "onepiecemod.move.maxim.desc": ("Une arche d'or de 100 blocs apparaît dans le ciel. Tes attaques la chargent ; réutilise Maxim pour y monter.", "A 100-block golden ark appears in the sky. Your attacks charge it; use Maxim again to board it."),
    "onepiecemod.maxim.energy": ("Énergie de l'arche : %s %%", 'Ark energy: %s%%'),
    "onepiecemod.maxim.full": ("L'arche est chargée !", 'The ark is fully charged!'),
    "entity.onepiecemod.maxim": ("Arche d'or", 'Golden Ark'),
    "block.onepiecemod.maxim_deck": ("Pont de l'arche", 'Ark deck'),
    "item.onepiecemod.pika_pika_fruit": ('Pika Pika no Mi', 'Pika Pika no Mi'),
    "entity.onepiecemod.pika": ('Pika', 'Pika'),
    "onepiecemod.fruit.tooltip.pika": ('Fruit de Kizaru (Logia de la lumière)', "Kizaru's fruit (light Logia)"),
    "onepiecemod.fruit.eaten.pika": ('Vous avez mangé le Pika Pika no Mi ! Vous ne savez plus nager.', 'You ate the Pika Pika no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.pika": ('Techniques du Pika Pika no Mi', 'Pika Pika no Mi techniques'),
    "onepiecemod.move.laser": ('Laser', 'Laser'),
    "onepiecemod.move.yata": ('Yata no Kagami (miroir)', 'Yata Mirror'),
    "onepiecemod.move.light_kick": ('Coup de pied lumière', 'Light Kick'),
    "onepiecemod.move.yasakani": ('Yasakani no Magatama', 'Yasakani Jewels'),
    "onepiecemod.move.murakumo": ('Ama no Murakumo (épée)', 'Light Sword'),
    "item.onepiecemod.ope_ope_fruit": ('Ope Ope no Mi', 'Ope Ope no Mi'),
    "entity.onepiecemod.ope": ('Ope', 'Ope'),
    "onepiecemod.fruit.tooltip.ope": ('Fruit de Trafalgar Law (chirurgie)', "Trafalgar Law's fruit (surgery)"),
    "onepiecemod.fruit.eaten.ope": ('Vous avez mangé le Ope Ope no Mi ! Vous ne savez plus nager.', 'You ate the Ope Ope no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.ope": ('Techniques du Ope Ope no Mi', 'Ope Ope no Mi techniques'),
    "item.onepiecemod.suna_suna_fruit": ('Suna Suna no Mi', 'Suna Suna no Mi'),
    "entity.onepiecemod.suna": ('Suna', 'Suna'),
    "onepiecemod.fruit.tooltip.suna": ('Fruit de Crocodile (Logia du sable)', "Crocodile's fruit (sand Logia)"),
    "onepiecemod.fruit.eaten.suna": ('Vous avez mangé le Suna Suna no Mi ! Vous ne savez plus nager.', 'You ate the Suna Suna no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.suna": ('Techniques du Suna Suna no Mi', 'Suna Suna no Mi techniques'),
    "onepiecemod.move.room": ("Room (salle d'opération)", 'Room'),
    "onepiecemod.move.shambles": ('Shambles (échange)', 'Shambles'),
    "onepiecemod.move.takt": ('Takt (lévitation)', 'Takt'),
    "onepiecemod.move.amputate": ('Amputate (grand coup)', 'Amputate'),
    "onepiecemod.move.mes": ('Mes (le cœur)', 'Mes'),
    "onepiecemod.move.gamma_knife": ('Gamma Knife', 'Gamma Knife'),
    "onepiecemod.move.spada": ('Desert Spada', 'Desert Spada'),
    "onepiecemod.move.sables": ('Sables (tempête de sable)', 'Sables'),
    "onepiecemod.move.girasole": ('Desert Girasole (gouffre)', 'Desert Girasole'),
    "onepiecemod.move.grande_espada": ('Desert Grande Espada', 'Desert Grande Espada'),
    "onepiecemod.move.ground_death": ('Ground Death (dessèchement)', 'Ground Death'),
    "item.onepiecemod.yuki_yuki_fruit": ('Yuki Yuki no Mi', 'Yuki Yuki no Mi'),
    "entity.onepiecemod.yuki": ('Neige', 'Snow'),
    "entity.onepiecemod.snow_soldier": ('Soldat de neige', 'Snow Soldier'),
    "onepiecemod.fruit.tooltip.yuki": ('Fruit de Monet (Logia de la neige)', "Monet's fruit (snow Logia)"),
    "onepiecemod.fruit.eaten.yuki": ('Vous avez mangé le Yuki Yuki no Mi ! Vous ne savez plus nager.', 'You ate the Yuki Yuki no Mi! You can no longer swim.'),
    "onepiecemod.menu.title.yuki": ('Techniques du Yuki Yuki no Mi', 'Yuki Yuki no Mi techniques'),
    "onepiecemod.move.snowballs": ('Rafale de neige (10 boules)', 'Snowball Barrage'),
    "onepiecemod.move.snowballs.desc": ("Une dizaine de boules de neige partent en rafale. Chaque boule qui touche ralentit l'ennemi pendant 5 secondes.", "About ten snowballs fly in a burst. Each one that hits slows the enemy for 5 seconds."),
    "onepiecemod.move.snowstep": ('Fonte de neige (passif)', 'Snow Melt'),
    "onepiecemod.move.snowstep.desc": ("Sur la neige, tu te fonds dedans : invisible et intouchable. Relance en visant de la neige pour réapparaître là-bas. Si tu quittes la neige, tu reprends forme aussitôt.", "On snow you melt into it: invisible and untouchable. Use it again aiming at snow to reappear there. Step off the snow and you re-form at once."),
    "onepiecemod.move.snowquake": ('Séisme de neige', 'Snow Quake'),
    "onepiecemod.move.snowquake.desc": ("Un petit séisme de neige file droit devant toi, projette en l'air et ralentit ceux qu'il croise.", "A small snow quake runs straight ahead, tossing up and slowing whatever it crosses."),
    "onepiecemod.move.snowmen": ('Soldats de neige (3 max)', 'Snow Soldiers'),
    "onepiecemod.move.snowmen.desc": ("Fait sortir un soldat de la neige autour de toi (accroupi : tous d'un coup), trois au plus. Ils se battent pour toi. Le feu les fait fondre.", "Raises a soldier from the snow around you (crouch: all at once), three at most. They fight for you. Fire melts them."),
    "onepiecemod.move.snowgear": ('Armement de neige', 'Snow Armament'),
    "onepiecemod.move.snowgear.desc": ("Forge une arme, un bouclier et une armure de neige. Vise un soldat pour les lui donner (accroupi : à tous), sinon c'est toi qui les portes.", "Forges a snow weapon, shield and armor. Aim at a soldier to give them to him (crouch: to all), otherwise you wear them."),
    "onepiecemod.move.blizzard": ('Mini blizzard (10 s)', 'Mini Blizzard'),
    "onepiecemod.move.blizzard.desc": ("Un blizzard tourne autour de toi comme une barrière pendant 10 secondes. Il blesse tout ce qu'il touche, et personne ne peut te toucher.", "A blizzard circles you like a barrier for 10 seconds. It hurts whatever it touches, and nobody can touch you."),
    "onepiecemod.move.snowfield": ('Terre de neige (50 blocs)', 'Land of Snow'),
    "onepiecemod.move.snowfield.desc": ("La neige recouvre le sol sur 50 blocs autour de toi et gèle les eaux calmes. Elle fond d'elle-même au bout d'un moment.", "Snow covers the ground for 50 blocks around you and freezes calm water. It melts away by itself after a while."),
    "onepiecemod.move.whiteout": ('Grand blizzard (20 s)', 'Great Blizzard'),
    "onepiecemod.move.whiteout.desc": ("Un immense blizzard de 20 blocs de rayon reste sur place 20 secondes : dégâts constants, ennemis ralentis (marche et attaque), gros dégâts à qui touche la barrière. Il disparaît si tu meurs.", "A huge 20-block blizzard stays in place for 20 seconds: constant damage, slowed enemies (movement and attacks), heavy damage to whoever touches the barrier. It vanishes if you die."),
    "item.onepiecemod.tsuki_tsuki_fruit": ('Tsuki Tsuki no Mi (Lune)', 'Tsuki Tsuki no Mi (Moon)'),
    "item.onepiecemod.moon_sword": ('Épée croissant de lune', 'Crescent Moon Sword'),
    "entity.onepiecemod.luna": ('Lune', 'Moon'),
    "onepiecemod.moon.sword.tooltip": ("Indestructible. Ne se jette pas, ne se perd pas.", "Unbreakable. Cannot be dropped or lost."),
    "onepiecemod.fruit.tooltip.lune": ('Fruit divin de la Lune : fort la nuit, épée croissant de lune', 'Divine Moon fruit: strong at night, crescent moon sword'),
    "onepiecemod.fruit.eaten.lune": ('Vous avez mangé le Tsuki Tsuki no Mi ! La lune est avec vous (mais pas dans l\'eau).', 'You ate the Tsuki Tsuki no Mi! The moon is with you (but not in water).'),
    "onepiecemod.menu.title.lune": ('Techniques du Tsuki Tsuki no Mi (Lune)', 'Tsuki Tsuki no Mi (Moon) techniques'),
    "onepiecemod.move.moonrift": ('Fissure lunaire (la nuit tombe)', 'Moonrift'),
    "onepiecemod.move.moonrift.desc": ("Une fissure s'ouvre dans le ciel et la nuit tombe. Sans nuit, aucune autre technique ne marche. Passif : la nuit tu es bien plus fort, plus rapide, plus résistant, et tu as ton épée croissant de lune.", "A rift opens in the sky and night falls. Without night, none of the other techniques work. Passive: at night you are much stronger, faster and tougher, and you carry your crescent moon sword."),
    "onepiecemod.move.moonslash": ('Croissant de lune', 'Crescent Slash'),
    "onepiecemod.move.moonslash.desc": ("Épée en main : un grand croissant de lune file droit vers l'endroit visé et transperce tout.", "Sword in hand: a great crescent flies straight at the aimed spot, piercing everything."),
    "onepiecemod.move.moongrow": ('Lame géante (x5, 10 s)', 'Giant Blade'),
    "onepiecemod.move.moongrow.desc": ("Épée en main : l'arme et sa portée sont cinq fois plus grandes pendant 10 secondes. Chaque coup balaie tout le devant.", "Sword in hand: the weapon and its reach are five times larger for 10 seconds. Each swing sweeps everything ahead."),
    "onepiecemod.move.moonpierce": ('Percée lunaire (30 blocs)', 'Moon Pierce'),
    "onepiecemod.move.moonpierce.desc": ("Épée en main : un dash fulgurant transperce l'adversaire le plus proche, jusqu'à 30 blocs.", "Sword in hand: a lightning dash pierces the nearest enemy, up to 30 blocks away."),
    "onepiecemod.move.moonblades": ('Lames de lune (20 blocs)', 'Moon Blades'),
    "onepiecemod.move.moonblades.desc": ("Épée en main : de petites lames en croissant partent dans toutes les directions et transpercent tout jusqu'à 20 blocs.", "Sword in hand: small crescent blades fly out in every direction, piercing everything up to 20 blocks."),
    "onepiecemod.move.moondash": ('Triple dash, pluie de croissants', 'Crescent Rain Dash'),
    "onepiecemod.move.moondash.desc": ("Épée en main : trois dashs de 10 blocs dans la direction visée, qui laissent derrière eux une pluie de croissants de lune.", "Sword in hand: three 10-block dashes in the aimed direction, each leaving a rain of crescents behind."),
    "onepiecemod.move.moonfall": ('Chute de la lune', 'Falling Moon'),
    "onepiecemod.move.moonfall.desc": ("Tu t'élances à plus de 30 blocs de haut et fais tomber une lune géante sur l'endroit visé : un cratère de 30 blocs.", "You leap over 30 blocks high and drop a giant moon on the aimed spot, leaving a 30-block crater."),
    "onepiecemod.move.bloodmoon": ('Lune rouge', 'Blood Moon'),
    "onepiecemod.move.bloodmoon.desc": ("Quand la lune est pleine (chaque technique la remplit un peu) : elle devient rouge sang, soumet tous les adversaires de l'île puis les tue sur le coup.", "When the moon is full (each technique fills it a little): it turns blood red, subdues every enemy on the island and kills them outright."),
    "onepiecemod.moon.day": ("Il fait jour : ouvre d'abord une fissure dans le ciel.", "It is day: open a rift in the sky first."),
    "onepiecemod.moon.nosword": ("Prends ton épée croissant de lune en main.", "Hold your crescent moon sword."),
    "onepiecemod.moon.notfull": ("La lune n'est pas encore pleine.", "The moon is not full yet."),
    "onepiecemod.moon.busy": ("Tu es sous la lune rouge.", "You are under the blood moon."),
    "onepiecemod.moon.submitted": ("La lune rouge vous a soumis...", "The blood moon has subdued you..."),
    "onepiecemod.snow.need": ("Il faut de la neige ici.", "You need snow here."),
    "onepiecemod.snow.nowhere": ("Vise de la neige pour réapparaître.", "Aim at snow to reappear."),
    "onepiecemod.snow.max": ("Trois soldats de neige au maximum.", "Three snow soldiers at most."),
    "onepiecemod.no_room": ("Ouvrez d'abord une Room (et restez dedans)", "Open a Room first (and stay inside)"),
    "onepiecemod.fruit.already": ("Vous avez déjà un fruit du démon.", "You already have a Devil Fruit."),
    "onepiecemod.fruit.given": ("Pouvoir donné.", "Power granted."),
    "onepiecemod.fruit.removed": ("Pouvoir retiré.", "Power removed."),
    "onepiecemod.disabled": ("L'eau ou le granit marin bloque vos pouvoirs !", "Water or seastone blocks your powers!"),
    "onepiecemod.hud.help": ("[%s] attaquer  [%s] choisir", "[%s] use  [%s] choose"),
    "onepiecemod.menu.title.bara": ("Techniques du Bara Bara no Mi", "Bara Bara no Mi techniques"),
    "onepiecemod.menu.title.mochi": ("Techniques du Mochi Mochi no Mi", "Mochi Mochi no Mi techniques"),
    "onepiecemod.move.tsuki": ("Mochi Tsuki (trident en vrille)", "Mochi Tsuki (drilling trident)"),
    "onepiecemod.move.yaki": ("Yaki Mochi (poing enflammé)", "Yaki Mochi (burning fist)"),
    "onepiecemod.move.kaku": ("Kaku Mochi (rafale de poings)", "Kaku Mochi (fist barrage)"),
    "onepiecemod.move.yanagi": ("Yanagi Mochi (piétinement)", "Yanagi Mochi (stomping tendrils)"),
    "onepiecemod.move.nagare": ("Nagare Mochi (vague collante)", "Nagare Mochi (sticky wave)"),
    "onepiecemod.move.donuts": ("Muso Donuts (poings géants)", "Muso Donuts (giant fists)"),
    "onepiecemod.move.zangiri": ("Zan Giri Mochi (charge en toupie)", "Zan Giri Mochi (spinning charge)"),
    "onepiecemod.move.body": ("Corps en mochi (les coups traversent)", "Mochi body (attacks pass through)"),
    "onepiecemod.move.ho": ("Bara Bara Ho (poing volant)", "Bara Bara Ho (flying fist)"),
    "onepiecemod.move.crawl": ("Chi wo Hau Bara Bara Ho (main rampante)", "Chi wo Hau Bara Bara Ho (crawling hand)"),
    "onepiecemod.move.senbei": ("Bara Bara Senbei (pieds-disques)", "Bara Bara Senbei (spinning feet)"),
    "onepiecemod.move.festival": ("Bara Bara Festival", "Bara Bara Festival"),
    "onepiecemod.move.circus": ("Kuchu Kirimomi Dai Circus", "Kuchu Kirimomi Dai Circus"),
    "onepiecemod.move.car": ("Bara Bara Car", "Bara Bara Car"),
    "onepiecemod.move.dodge": ("Esquive en morceaux", "Split dodge"),
    "onepiecemod.move.disarm": ("Désarmement", "Disarm"),
    "onepiecemod.move.float": ("Flottaison", "Float"),
    "key.categories.onepiecemod": ("Mod One Piece", "One Piece Mod"),
    "key.onepiecemod.use": ("Lancer la technique", "Use technique"),
    "key.onepiecemod.menu": ("Choisir la technique", "Choose technique"),
    "key.onepiecemod.skills": ("Arbre de compétences", "Skill tree"),
    "onepiecemod.skills.banner": ("Arbre de Compétences", "Skill Tree"),
    "onepiecemod.skills.tab.0": ("Combat", "Combat"),
    "onepiecemod.skills.tab.1": ("Fruit du Démon", "Devil Fruit"),
    "onepiecemod.skills.tab.2": ("Haki", "Haki"),
    "onepiecemod.skills.tab.3": ("Aventure", "Adventure"),
    "onepiecemod.skills.tab.4": ("Divers", "Misc"),
    "onepiecemod.skills.soon": ("Bientôt disponible", "Coming soon"),
    "onepiecemod.skills.points": ("Niveaux : %s", "Levels: %s"),
    "onepiecemod.skills.count": ("Techniques : %s / %s", "Techniques: %s / %s"),
    "onepiecemod.skills.price": ("Coût : %s niveaux", "Cost: %s levels"),
    "onepiecemod.skills.price_free": ("Coût : gratuit", "Cost: free"),
    "onepiecemod.skills.button.unlock": ("Débloquer", "Unlock"),
    "onepiecemod.skills.button.no_xp": ("Pas assez de niveaux", "Not enough levels"),
    "onepiecemod.skills.button.done": ("Débloquée", "Unlocked"),
    "onepiecemod.skills.button.locked": ("Verrouillée", "Locked"),
    "onepiecemod.skills.up.cooldown": ("Recharge plus rapide", "Faster cooldown"),
    "onepiecemod.skills.up.force": ("Plus de dégâts", "More damage"),
    "onepiecemod.skills.up.level": ("Niveau %s / %s", "Level %s / %s"),
    "onepiecemod.skills.up.cooldown.effect": ("-%s %% de temps de recharge", "-%s%% cooldown"),
    "onepiecemod.skills.up.force.effect": ("+%s %% de dégâts", "+%s%% damage"),
    "onepiecemod.skills.up.step": ("Chaque niveau : %s", "Each level: %s"),
    "onepiecemod.skills.legend.force": ("Force", "Power"),
    "onepiecemod.skills.boost.damage": ("Plus de dégâts", "More damage"),
    "onepiecemod.skills.boost.damage.effect": ("+%s %% de dégâts", "+%s%% damage"),
    "onepiecemod.skills.boost.balls": ("Plus de boules", "More balls"),
    "onepiecemod.skills.boost.balls.effect": ("+%s boules par rafale", "+%s balls per volley"),
    "onepiecemod.skills.boost.dragons": ("Plus de dragons", "More dragons"),
    "onepiecemod.skills.boost.dragons.effect": ("+%s dragon(s) envoyé(s) en plus", "+%s extra dragon(s) sent"),
    "onepiecemod.skills.boost.energy": ("Moins d'énergie nécessaire", "Less energy needed"),
    "onepiecemod.skills.boost.energy.effect": ("-%s %% d'énergie pour charger l'arche", "-%s%% energy to charge the ark"),
    "onepiecemod.skills.boost.cage": ("Cage plus grande", "Bigger cage"),
    "onepiecemod.skills.boost.cage.effect": ("+%s %% de taille de la cage", "+%s%% cage size"),
    "onepiecemod.skills.boost.thread": ("Fils plus longs", "Longer threads"),
    "onepiecemod.skills.boost.thread.effect": ("+%s %% de portée des fils", "+%s%% thread reach"),
    "onepiecemod.skills.boost.heal": ("Soin renforcé", "Stronger healing"),
    "onepiecemod.skills.boost.heal.effect": ("+%s %% de soin", "+%s%% healing"),
    "onepiecemod.skills.boost.zone": ("Zone plus grande", "Bigger area"),
    "onepiecemod.skills.boost.zone.effect": ("+%s %% de zone d'effet", "+%s%% area"),
    "onepiecemod.skills.boost.lift": ("Soulèvement plus haut", "Higher lift"),
    "onepiecemod.skills.boost.lift.effect": ("+%s %% de hauteur", "+%s%% height"),
    "onepiecemod.skills.boost.meteor": ("Météorite géante", "Giant meteorite"),
    "onepiecemod.skills.boost.meteor.effect": ("+%s %% de taille et de blocs avalés", "+%s%% size and blocks absorbed"),
    "onepiecemod.skills.button.upgrade": ("Améliorer", "Upgrade"),
    "onepiecemod.skills.button.max": ("Niveau max", "Max level"),
    "onepiecemod.skills.button.need": ("Débloque d'abord la technique", "Unlock the technique first"),
    "onepiecemod.skill.upgraded": ("%s amélioré : niveau %s", "%s upgraded: level %s"),
    "onepiecemod.skill.max": ("Déjà au niveau maximum.", "Already at the maximum level."),
    "onepiecemod.skill.up_locked": ("Débloque d'abord cette technique.", "Unlock this technique first."),
    "onepiecemod.skills.nofruit": ("Mange un fruit du démon pour voir son arbre.", "Eat a Devil Fruit to see its tree."),
    "onepiecemod.skills.title": ("Arbre de compétences", "Skill tree"),
    "onepiecemod.skills.levels": ("Niveaux d'expérience : %s", "Experience levels: %s"),
    "onepiecemod.skills.free": ("Gratuit en mode créatif", "Free in creative mode"),
    "onepiecemod.skills.cost": ("%s niv.", "%s lvl."),
    "onepiecemod.skills.cooldown": ("Recharge : %s s", "Cooldown: %s s"),
    "onepiecemod.skills.hint": ("Clique sur la prochaine technique pour la débloquer : de la plus faible à la plus forte.", "Click the next technique to unlock it: from the weakest to the strongest."),
    "onepiecemod.skill.locked": ("Technique verrouillée : débloque-la dans l'arbre de compétences.", "Locked technique: unlock it in the skill tree."),
    "onepiecemod.skill.locked_tag": ("verrouillée", "locked"),
    "onepiecemod.skill.unlocked": ("Technique débloquée : %s", "Technique unlocked: %s"),
    "onepiecemod.skill.no_xp": ("Il te faut %s niveaux d'expérience pour la débloquer.", "You need %s experience levels to unlock it."),
    "onepiecemod.skill.done": ("Toutes les techniques de ce fruit sont débloquées.", "Every technique of this fruit is unlocked."),
    "onepiecemod.skill.nofruit": ("Tu n'as pas de fruit du démon.", "You have no Devil Fruit."),
}


def main():
    world.generate()
    LANG.update(world.lang())
    fruit_texture()
    kairoseki_texture()
    mochi_textures()
    new_textures()
    yami_textures()
    supa_textures()
    zushi_textures()
    soru_textures()
    gura_textures()
    ito_textures()
    yomi_textures()
    soul_skull_texture()
    biscuit_textures()
    element_textures()
    meteor_textures()
    plain_texture()
    gold_textures()
    blade_arm_textures()
    skillgui.generate(save)
    skillicons.generate(save)
    for index, name in enumerate(("fr_fr", "en_us")):
        write(ASSETS / f"lang/{name}.json", {key: value[index] for key, value in LANG.items()})
    write(ASSETS / "models/item/bara_bara_fruit.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/bara_bara_fruit"}})
    write(ASSETS / "models/item/mochi_mochi_fruit.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/mochi_mochi_fruit"}})
    for block in ("mochi_block", "mochi_haki_block"):
        write(ASSETS / f"models/block/{block}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{block}"}})
        write(ASSETS / f"blockstates/{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    for fish in ["jelly_moon","jelly_bell","jelly_lantern","crab_red","crab_spider","puffer","manta","arapaima","seahorse","starfish","sunfish","angler","angel","tang", 'tuna', 'octopus', 'dolphin', 'eel', 'ray', 'common', 'lobster', 'clown', 'shark', 'moray', 'pelican']:
        write(ASSETS / f"models/item/fish_{fish}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
    for monster in ("bone_eel", "swordfish", "ribbonfish", "cloud_dragon", "moray", "hammer_shark", "ice_serpent", "kraken"):
        write(ASSETS / f"models/item/sea_{monster}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
    write(DATA / NS / "recipe/mochi_mochi_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["SBS", "BGB", "SBS"],
        "key": {"S": {"item": "minecraft:sugar"}, "B": {"item": "minecraft:slime_ball"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:mochi_mochi_fruit", "count": 1}})
    for fruit in ("hana_hana_fruit", "jiki_jiki_fruit"):
        write(ASSETS / f"models/item/{fruit}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/{fruit}"}})
    for block in ("scrap_block", "scrap_dark_block", "magnet_beam_block"):
        write(ASSETS / f"models/block/{block}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{block}"}})
        write(ASSETS / f"blockstates/{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(DATA / NS / "recipe/hana_hana_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["PFP", "FGF", "PFP"],
        "key": {"P": {"item": "minecraft:pink_dye"}, "F": {"tag": "minecraft:small_flowers"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:hana_hana_fruit", "count": 1}})
    write(DATA / NS / "recipe/jiki_jiki_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["IRI", "RGR", "IRI"],
        "key": {"I": {"item": "minecraft:iron_ingot"}, "R": {"item": "minecraft:redstone"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:jiki_jiki_fruit", "count": 1}})
    # le pont de l'arche ne se voit pas
    write(ASSETS / "models/block/maxim_deck.json", {"textures": {"particle": "minecraft:block/gold_block"}})
    write(ASSETS / "blockstates/maxim_deck.json", {"variants": {"": {"model": f"{NS}:block/maxim_deck"}}})
    write(ASSETS / "models/item/yami_yami_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/yami_yami_fruit"}})
    for block in ("dark_block", "dark_glow_block"):
        write(ASSETS / f"models/block/{block}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{block}"}})
        write(ASSETS / f"blockstates/{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(DATA / NS / "recipe/yami_yami_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["OIO", "IGI", "OIO"],
        "key": {"O": {"item": "minecraft:obsidian"}, "I": {"item": "minecraft:ink_sac"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:yami_yami_fruit", "count": 1}})
    write(ASSETS / "models/item/supa_supa_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/supa_supa_fruit"}})
    for block in ("blade_block", "blade_edge_block"):
        write(ASSETS / f"models/block/{block}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{block}"}})
        write(ASSETS / f"blockstates/{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(DATA / NS / "recipe/supa_supa_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["IFI", "FGF", "IFI"],
        "key": {"I": {"item": "minecraft:iron_ingot"}, "F": {"item": "minecraft:flint"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:supa_supa_fruit", "count": 1}})
    write(ASSETS / "models/item/zushi_zushi_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/zushi_zushi_fruit"}})
    write(DATA / NS / "recipe/zushi_zushi_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CEC", "EGE", "CEC"],
        "key": {"C": {"item": "minecraft:cobblestone"}, "E": {"item": "minecraft:ender_pearl"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:zushi_zushi_fruit", "count": 1}})
    write(ASSETS / "models/item/soru_soru_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/soru_soru_fruit"}})
    write(DATA / NS / "recipe/soru_soru_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["SBS", "BGB", "SBS"],
        "key": {"S": {"item": "minecraft:soul_sand"}, "B": {"item": "minecraft:sweet_berries"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:soru_soru_fruit", "count": 1}})
    write(ASSETS / "models/item/gura_gura_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/gura_gura_fruit"}})
    write(DATA / NS / "recipe/gura_gura_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CTC", "TGT", "CTC"],
        "key": {"C": {"item": "minecraft:stone"}, "T": {"item": "minecraft:tnt"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:gura_gura_fruit", "count": 1}})
    write(ASSETS / "models/item/ito_ito_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/ito_ito_fruit"}})
    write(DATA / NS / "recipe/ito_ito_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["PSP", "SGS", "PSP"],
        "key": {"P": {"item": "minecraft:pink_dye"}, "S": {"item": "minecraft:string"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:ito_ito_fruit", "count": 1}})
    write(ASSETS / "models/item/yomi_yomi_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/yomi_yomi_fruit"}})
    write(DATA / NS / "recipe/yomi_yomi_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["BLB", "LGL", "BLB"],
        "key": {"B": {"item": "minecraft:bone"}, "L": {"item": "minecraft:lime_dye"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:yomi_yomi_fruit", "count": 1}})
    write(ASSETS / "models/item/bisu_bisu_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/bisu_bisu_fruit"}})
    write(DATA / NS / "recipe/bisu_bisu_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["WCW", "CGC", "WCW"],
        "key": {"W": {"item": "minecraft:wheat"}, "C": {"item": "minecraft:cookie"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:bisu_bisu_fruit", "count": 1}})
    write(ASSETS / "models/item/mera_mera_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/mera_mera_fruit"}})
    write(DATA / NS / "recipe/mera_mera_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:coal"}, "S": {"item": "minecraft:blaze_powder"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:mera_mera_fruit", "count": 1}})
    write(ASSETS / "models/item/hie_hie_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/hie_hie_fruit"}})
    write(DATA / NS / "recipe/hie_hie_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:snowball"}, "S": {"item": "minecraft:ice"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:hie_hie_fruit", "count": 1}})
    write(ASSETS / "models/item/magu_magu_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/magu_magu_fruit"}})
    write(DATA / NS / "recipe/magu_magu_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:magma_cream"}, "S": {"item": "minecraft:magma_block"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:magu_magu_fruit", "count": 1}})
    write(ASSETS / "models/item/goro_goro_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/goro_goro_fruit"}})
    write(DATA / NS / "recipe/goro_goro_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:copper_ingot"}, "S": {"item": "minecraft:lightning_rod"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:goro_goro_fruit", "count": 1}})
    write(ASSETS / "models/item/pika_pika_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/pika_pika_fruit"}})
    write(DATA / NS / "recipe/pika_pika_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:glowstone_dust"}, "S": {"item": "minecraft:amethyst_shard"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:pika_pika_fruit", "count": 1}})
    write(ASSETS / "models/item/ope_ope_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/ope_ope_fruit"}})
    write(DATA / NS / "recipe/ope_ope_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:redstone"}, "S": {"item": "minecraft:bone"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:ope_ope_fruit", "count": 1}})
    write(ASSETS / "models/item/suna_suna_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/suna_suna_fruit"}})
    write(DATA / NS / "recipe/suna_suna_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:sand"}, "S": {"item": "minecraft:sandstone"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:suna_suna_fruit", "count": 1}})
    write(ASSETS / "models/item/yuki_yuki_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/yuki_yuki_fruit"}})
    write(DATA / NS / "recipe/yuki_yuki_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:snow_block"}, "S": {"item": "minecraft:packed_ice"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:yuki_yuki_fruit", "count": 1}})
    write(ASSETS / "models/item/tsuki_tsuki_fruit.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/tsuki_tsuki_fruit"}})
    write(ASSETS / "models/item/moon_sword.json", {"parent": "minecraft:item/handheld", "textures": {"layer0": f"{NS}:item/moon_sword"}})
    write(DATA / NS / "recipe/tsuki_tsuki_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["CSC", "SGS", "CSC"],
        "key": {"C": {"item": "minecraft:quartz_block"}, "S": {"item": "minecraft:crying_obsidian"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:tsuki_tsuki_fruit", "count": 1}})
    write(ASSETS / "models/block/kairoseki_block.json",
          {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/kairoseki_block"}})
    write(ASSETS / "models/item/kairoseki_block.json", {"parent": f"{NS}:block/kairoseki_block"})
    write(ASSETS / "blockstates/kairoseki_block.json", {"variants": {"": {"model": f"{NS}:block/kairoseki_block"}}})

    write(DATA / NS / "loot_table/blocks/kairoseki_block.json", {
        "type": "minecraft:block",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:kairoseki_block"}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    for tag in ("mineable/pickaxe", "needs_iron_tool"):
        write(DATA / f"minecraft/tags/block/{tag}.json", {"values": [f"{NS}:kairoseki_block"]})
    write(DATA / NS / "recipe/bara_bara_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["ARA", "RGR", "ARA"],
        "key": {"A": {"item": "minecraft:amethyst_shard"}, "R": {"item": "minecraft:red_dye"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:bara_bara_fruit", "count": 1}})
    write(DATA / NS / "recipe/kairoseki_block.json", {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["PIP", "ISI", "PIP"],
        "key": {"P": {"item": "minecraft:prismarine_shard"}, "I": {"item": "minecraft:iron_ingot"}, "S": {"item": "minecraft:stone"}},
        "result": {"id": f"{NS}:kairoseki_block", "count": 1}})


if __name__ == "__main__":
    main()
