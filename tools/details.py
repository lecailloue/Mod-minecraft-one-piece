"""Le decor detaille des iles, d'apres l'image de reference : des centaines de blocs (roches, dalles, sols,
feuillages, fleurs, herbes, grandes plantes, tapis, lianes) et la liste des arbres de chaque ile.

Tout ce qui est ici est lu par la feature Java « decor » a travers onepiece_decor.json."""
import json
import math
import random
from pathlib import Path

from PIL import Image

import sea
import sweets

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"
ASSETS = ROOT / "assets/onepiecemod"
DATA = ROOT / "data"
NS = "onepiecemod"


def rgb(h):
    return ((h >> 16) & 255, (h >> 8) & 255, h & 255)


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def grain(rng, colour, amount=8):
    g = rng.randrange(-amount, amount + 1)
    return tuple(max(0, min(255, c + g)) for c in colour[:3])


def blank():
    return Image.new("RGBA", (16, 16), (0, 0, 0, 0))


def dot(img, rng, x, y, colour, amount=7):
    if 0 <= x < 16 and 0 <= y < 16:
        img.putpixel((x, y), grain(rng, colour, amount) + (255,))


# --------------------------------------------------------------------------- textures

def patches(rng, colours, scale=4):
    """Un fond fait de taches douces : plus riche qu'un bruit pixel par pixel."""
    cells = {(i, k): rng.random() for i in range(-1, 18) for k in range(-1, 18)}

    def value(x, y, s):
        fx, fy = x / s, y / s
        x0, y0 = int(fx), int(fy)
        n = max(1, 16 // s)
        a, b = cells[(x0 % n, y0 % n)], cells[((x0 + 1) % n, y0 % n)]
        c, d = cells[(x0 % n, (y0 + 1) % n)], cells[((x0 + 1) % n, (y0 + 1) % n)]
        u, v = fx - x0, fy - y0
        return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v

    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            v = value(x, y, scale) * 0.65 + value(x + 5, y + 3, 2) * 0.35 + rng.uniform(-0.12, 0.12)
            colour = colours[min(len(colours) - 1, max(0, int((v - 0.2) / 0.6 * len(colours))))]
            img.putpixel((x, y), grain(rng, colour, 6) + (255,))
    return img


def ground(rng, colours):
    """Le dessus d'un sol : un grain fin et peu contraste, pour qu'on ne voie pas le bord des blocs."""
    mean = tuple(sum(c[i] for c in colours) // len(colours) for i in range(3))
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            if rng.random() < 0.72:
                k = rng.choice((0.93, 0.96, 1.0, 1.0, 1.03, 1.07))
                colour = tuple(min(255, int(c * k)) for c in mean)
            else:
                colour = mix(mean, rng.choice(colours), 0.45)
            img.putpixel((x, y), grain(rng, colour, 4) + (255,))
    return img


def fringe(rng, top):
    """L'herbe qui retombe sur le cote : le reste est transparent et laisse voir la terre du dessous."""
    img = blank()
    for x in range(16):
        depth = rng.choice((2, 3, 3, 3, 4, 4, 5))
        for y in range(depth):
            colour = top.getpixel((x, rng.randrange(16)))[:3]
            if y == depth - 1:
                colour = mix(colour, (0, 0, 0), 0.14)
            img.putpixel((x, y), colour + (255,))
    return img


# le bloc qui se trouve sous le sol : (cotes, dessous)
UNDER = {"dirt": ("dirt", "dirt"), "stone": ("stone", "stone"), "calcite": ("calcite", "calcite"),
         "sandstone": ("sandstone_top", "sandstone_top"), "tuff": ("tuff", "tuff")}


def turned(model):
    """Quatre rotations tirees au hasard : le motif ne se repete plus d'un bloc a l'autre."""
    return {"variants": {"": [{"model": model}] + [{"model": model, "y": angle} for angle in (90, 180, 270)]}}


def soil_model(name, under):
    """Comme le bloc d'herbe de Minecraft : les cotes reprennent exactement la terre, avec l'herbe par-dessus."""
    side, bottom = (f"minecraft:block/{texture}" for texture in UNDER[under])
    ref = f"{NS}:block/{name}"
    sides = ("north", "south", "west", "east")
    faces = {face: {"texture": "#side", "cullface": face} for face in sides}
    faces["up"] = {"texture": "#top", "cullface": "up"}
    faces["down"] = {"texture": "#bottom", "cullface": "down"}
    write(ASSETS / f"models/block/{name}.json", {
        "parent": "minecraft:block/block", "render_type": "minecraft:cutout_mipped",
        "textures": {"particle": side, "side": side, "bottom": bottom, "top": f"{ref}_top", "overlay": f"{ref}_overlay"},
        "elements": [
            {"from": [0, 0, 0], "to": [16, 16, 16], "faces": faces},
            {"from": [0, 0, 0], "to": [16, 16, 16],
             "faces": {face: {"texture": "#overlay", "cullface": face} for face in sides}}]})
    write(ASSETS / f"blockstates/{name}.json", turned(ref))


def rock_texture(rng, base, style, accent=None):
    dark, light = mix(base, (0, 0, 0), 0.28), mix(base, (255, 255, 255), 0.18)
    img = patches(rng, [dark, mix(dark, base, 0.6), base, base, mix(base, light, 0.7)])
    if style == "strates":
        for y in range(16):
            band = (y + 1) // 3 % 3
            shade = (dark, base, light)[band]
            for x in range(16):
                old = img.getpixel((x, y))[:3]
                img.putpixel((x, y), mix(old, shade, 0.6) + (255,))
    if style in ("fissures", "strates", "mousse", "neige"):
        for _ in range(4):
            x, y = rng.randrange(16), rng.randrange(16)
            for _ in range(rng.randrange(3, 8)):
                dot(img, rng, x % 16, y % 16, dark, 4)
                dot(img, rng, x % 16, (y - 1) % 16, light, 4)
                x += rng.choice((-1, 0, 1, 1))
                y += rng.choice((0, 1))
    if style in ("mousse", "neige"):
        for x in range(16):
            depth = rng.randrange(2, 8) if rng.random() < 0.8 else 0
            for y in range(depth):
                dot(img, rng, x, y, accent if y < depth - 1 else mix(accent, dark, 0.35), 12)
        for _ in range(14):
            dot(img, rng, rng.randrange(16), rng.randrange(16), accent, 14)
    return img


def leaf_texture(rng, colours, style):
    """Des petites feuilles qui se chevauchent, avec des trous et une ombre : le feuillage parait epais."""
    a, b, c = colours
    shadow = mix(a, (0, 0, 0), 0.38)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            img.putpixel((x, y), grain(rng, shadow, 6) + (0 if rng.random() < 0.16 else 255,))
    shapes = {"feuille": [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1)], "petale": [(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)],
              "aiguille": [(0, 0), (1, 1), (2, 2), (3, 2)], "palme": [(0, 1), (1, 1), (2, 0), (3, 0), (1, 2)]}
    shape = shapes[style]
    for n in range(34):
        ox, oy = rng.randrange(16), rng.randrange(16)
        colour = a if n < 12 else (b if n < 26 else c)
        flip = rng.random() < 0.5
        for i, (dx, dy) in enumerate(shape):
            tint = mix(colour, (255, 255, 255), 0.14) if i == 0 else colour
            img.putpixel(((ox + (-dx if flip else dx)) % 16, (oy + dy) % 16), grain(rng, tint, 7) + (255,))
    if style == "petale":
        for _ in range(7):
            x, y = rng.randrange(16), rng.randrange(16)
            img.putpixel((x, y), grain(rng, mix(c, (255, 255, 255), 0.55), 5) + (255,))
    return img


def cap_texture(rng, base, spot):
    img = patches(rng, [mix(base, (0, 0, 0), 0.18), base, base, mix(base, (255, 255, 255), 0.1)])
    for cx, cy, r in ((3, 3, 1.6), (11, 6, 2.0), (6, 12, 1.3), (13, 14, 0.8)):
        for y in range(16):
            for x in range(16):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    dot(img, rng, x, y, spot, 5)
                elif (x - cx) ** 2 + (y - cy - 1) ** 2 <= r * r:
                    dot(img, rng, x, y, mix(base, (0, 0, 0), 0.3), 5)
    return img


def ice_texture(rng, base):
    light, dark = mix(base, (255, 255, 255), 0.55), mix(base, (30, 60, 140), 0.28)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            facet = ((x + 2 * y) // 6 + (2 * x - y) // 7) % 3
            colour = (dark, base, mix(base, light, 0.6))[facet]
            if (x + y * 2) % 11 == 0 or (x * 2 - y) % 13 == 0:
                colour = light
            img.putpixel((x, y), grain(rng, colour, 6) + (255,))
    return img


def log_texture(rng, bark, style="ecorce"):
    dark, light = mix(bark, (0, 0, 0), 0.34), mix(bark, (255, 255, 255), 0.16)
    img = Image.new("RGBA", (16, 16))
    columns = [rng.choice((dark, bark, bark, light)) for _ in range(16)]
    for y in range(16):
        for x in range(16):
            colour = columns[x] if rng.random() < 0.84 else rng.choice((dark, bark))
            if style == "bambou":
                colour = dark if y % 8 == 0 else (light if y % 8 == 1 else (light if x in (4, 5) else bark))
            elif style == "cactus":
                colour = dark if x % 4 == 0 else (light if x % 4 == 2 and y % 3 == 0 else bark)
            elif style == "pied":
                colour = mix(bark, dark, 0.45) if x % 5 == 0 and rng.random() < 0.6 else (light if x % 5 == 2 else bark)
            img.putpixel((x, y), grain(rng, colour, 7) + (255,))
    end = Image.new("RGBA", (16, 16))
    wood = mix(bark, (230, 200, 150), 0.6)
    for y in range(16):
        for x in range(16):
            ring = max(abs(x - 7.5), abs(y - 7.5))
            colour = dark if ring > 7 else (mix(wood, dark, 0.3) if int(ring) % 3 == 1 else wood)
            end.putpixel((x, y), grain(rng, colour, 6) + (255,))
    return img, end


def carpet_texture(rng, colours, style):
    img = blank()
    if style == "cailloux":
        for _ in range(7):
            x, y, c = rng.randrange(1, 14), rng.randrange(1, 14), rng.choice(colours)
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1))[: rng.randrange(3, 6)]:
                dot(img, rng, x + dx, y + dy, mix(c, (255, 255, 255), 0.2) if dy == 0 else c)
        return img
    count = {"petales": 16, "feuilles": 20, "neige": 40}[style]
    cx, cy = rng.uniform(5, 11), rng.uniform(5, 11)
    placed = 0
    while placed < count:
        x, y, c = rng.randrange(16), rng.randrange(16), rng.choice(colours)
        if rng.random() > max(0.04, 1 - math.hypot(x - cx, y - cy) / 8):
            continue
        placed += 1
        dot(img, rng, x, y, c)
        dot(img, rng, x + 1, y, mix(c, (255, 255, 255), 0.18))
        if style != "neige":
            dot(img, rng, x, y + 1, mix(c, (0, 0, 0), 0.18))
    return img


STEM = (58, 122, 42)


def plant_texture(rng, style, petal, centre, stem=STEM):
    """Les fleurs et les herbes, en croix."""
    img = blank()

    def stalk(x, top, colour=stem, lean=0):
        cx = x
        for y in range(15, top - 1, -1):
            if lean and y % 4 == 0 and y < 13:
                cx += lean
            dot(img, rng, cx, y, colour)
        return cx

    def leaves(x, y):
        for dx, dy in ((-1, 0), (-2, -1), (1, 1), (2, 0)):
            dot(img, rng, x + dx, y + dy, mix(stem, (160, 220, 90), 0.3))

    if style == "marguerite":
        for x, top in ((4, 8), (11, 6), (8, 11)):
            stalk(x, top)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)):
                dot(img, rng, x + dx, top + dy, petal)
            dot(img, rng, x, top, centre)
        leaves(8, 13)
    elif style == "tulipe":
        for x, top in ((5, 7), (10, 5)):
            stalk(x, top + 3)
            for dx, dy in ((-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (-1, 2), (0, 2), (1, 2), (0, 0)):
                dot(img, rng, x + dx, top + dy, centre if (dx, dy) == (0, 0) else petal)
        leaves(7, 13)
    elif style == "clochette":
        stalk(7, 3)
        for bx, by in ((9, 4), (4, 6), (10, 8), (5, 10)):
            dot(img, rng, (bx + 7) // 2, by - 1, stem)
            for dx, dy in ((0, 0), (-1, 1), (0, 1), (1, 1), (-1, 2), (1, 2)):
                dot(img, rng, bx + dx, by + dy, centre if dy == 2 else petal)
        leaves(7, 13)
    elif style == "etoile":
        stalk(8, 7)
        for d in range(1, 4):
            for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
                dot(img, rng, 8 + dx, 6 + dy, petal)
        for dx, dy in ((0, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            dot(img, rng, 8 + dx, 6 + dy, centre)
        leaves(8, 12)
    elif style == "boule":
        for x, top, r in ((5, 7, 2.3), (11, 9, 1.8), (9, 4, 1.6)):
            stalk(x, top)
            for yy in range(16):
                for xx in range(16):
                    if (xx - x) ** 2 + (yy - top) ** 2 <= r * r:
                        dot(img, rng, xx, yy, centre if rng.random() < 0.3 else petal, 12)
        leaves(8, 13)
    elif style == "epi":
        for x, top in ((4, 5), (8, 2), (12, 7)):
            stalk(x, top)
            for y in range(top, top + 7):
                width = 0 if y == top else 1
                for dx in range(-width, width + 1):
                    if rng.random() < 0.85:
                        dot(img, rng, x + dx, y, centre if (dx + y) % 3 == 0 else petal, 12)
        leaves(8, 13)
    elif style == "champignon":
        for x, top, w in ((5, 9, 3), (11, 6, 3), (9, 12, 2)):
            for y in range(top + 2, 16):
                dot(img, rng, x, y, (222, 214, 196))
                dot(img, rng, x + 1, y, (196, 186, 170))
            for dy, ww in ((0, w - 1), (1, w), (2, w)):
                for dx in range(-ww, ww + 2):
                    dot(img, rng, x + dx, top + dy - 1, centre if (dx * 3 + dy) % 5 == 0 else petal)
    elif style == "cristal":
        for x, top, w in ((5, 8, 2), (9, 3, 2), (12, 9, 1), (7, 11, 1)):
            for y in range(top, 16):
                ww = min(w, (y - top) // 2)
                for dx in range(-ww, ww + 1):
                    dot(img, rng, x + dx, y, centre if dx < 0 else petal, 14)
    elif style == "herbe":
        for x in range(1, 16, 2):
            top, lean = rng.randrange(4, 11), rng.choice((-1, 0, 0, 1))
            cx = x
            for y in range(15, top - 1, -1):
                if y % 4 == 1:
                    cx += lean
                dot(img, rng, cx, y, centre if y < top + 2 else petal, 12)
    elif style == "fougere":
        for x, top, lean in ((8, 3, 0), (5, 6, -1), (11, 6, 1)):
            cx = x
            for y in range(15, top - 1, -1):
                if lean and y % 3 == 0:
                    cx += lean
                dot(img, rng, cx, y, centre)
                if y % 2 == 0 and y < 14:
                    w = 1 + (y - top) // 4
                    for d in range(1, w + 1):
                        dot(img, rng, cx - d, y - d // 2, petal, 10)
                        dot(img, rng, cx + d, y - d // 2, petal, 10)
    elif style == "buisson":
        for y in range(5, 16):
            for x in range(16):
                if ((x - 7.5) / 7.2) ** 2 + ((y - 11) / 5.6) ** 2 <= 1 and rng.random() < 0.82:
                    dot(img, rng, x, y, centre if rng.random() < 0.09 else mix(petal, (0, 0, 0), rng.random() * 0.3), 10)
    elif style == "epines":
        for x, top, lean in ((8, 4, 0), (6, 7, -1), (10, 6, 1), (8, 9, 1), (7, 10, -1)):
            cx = x
            for y in range(15, top - 1, -1):
                if lean and y % 2 == 0:
                    cx += lean
                dot(img, rng, cx, y, petal)
                if y % 4 == 1:
                    dot(img, rng, cx + (lean or 1), y, centre)
    return img


def tall_textures(rng, style, petal, centre):
    """Les grandes plantes sur deux blocs : (bas, haut)."""
    low, high = blank(), blank()
    leaf = mix(STEM, (150, 210, 80), 0.35)
    if style == "lupin":
        for x in (4, 8, 12):
            for y in range(16):
                dot(img=low, rng=rng, x=x, y=y, colour=STEM)
            for y in range(6, 16, 3):
                for d in (1, 2):
                    dot(low, rng, x - d, y - d + 1, leaf, 12)
                    dot(low, rng, x + d, y - d + 2, leaf, 12)
        for x, top in ((4, 4), (8, 0), (12, 6)):
            for y in range(top, 16):
                width = 0 if y - top < 1 else (1 if y - top < 4 else 2)
                for dx in range(-width, width + 1):
                    if rng.random() < 0.82 - 0.12 * (abs(dx) > 1):
                        dot(high, rng, x + dx, y, centre if (dx + y) % 4 == 0 else petal, 14)
    else:  # hautes herbes ou fougere geante
        for x in range(1, 16, 2):
            lean = rng.choice((-1, 0, 1))
            for y in range(16):
                dot(low, rng, x, y, petal, 12)
                if y % 5 == 2:
                    dot(low, rng, x + lean, y, centre, 10)
            top, cx = rng.randrange(2, 11), x
            for y in range(15, top - 1, -1):
                if y % 4 == 0:
                    cx += lean
                dot(high, rng, cx, y, centre if y < top + 3 else petal, 12)
    return low, high


def vine_texture(rng, colour, bud):
    img = blank()
    for x in (2, 5, 9, 12, 14):
        cx, end = x, rng.randrange(8, 17)
        for y in range(end):
            if rng.random() < 0.2:
                cx += rng.choice((-1, 1))
            dot(img, rng, cx, y, mix(colour, (0, 0, 0), 0.25), 10)
            if y % 3 == 1:
                dot(img, rng, cx + rng.choice((-1, 1)), y, colour, 16)
            if bud and y == end - 1 and rng.random() < 0.6:
                dot(img, rng, cx, y, bud, 6)
    return img


# --------------------------------------------------------------------------- la palette d'une ile

class Palette:
    """Les blocs d'une ile et la facon de les disposer."""

    def __init__(self, key, fr, under="dirt", soil=((110, 160, 70),)):
        self.key, self.fr, self.under = key, fr, under
        self.main = tuple(sum(c[i] for c in soil) // len(soil) for i in range(3))
        self.blocks = []
        self.rng = random.Random("decor-" + key)
        self.soils, self.rocks, self.slabs, self.vine = [], [], [], None
        self.cover = {"open": [], "under": [], "meadow": [], "open_density": 0.3, "under_density": 0.45, "meadow_density": 0.5,
                      "meadow_cut": 0.25}
        self.trees = []
        self.boulders, self.fallen, self.cliff = 0.25, 0.12, 3

    def add(self, suffix, kind, name, light=0, base=None):
        full = f"{self.key}_{suffix}"
        entry = {"name": full, "kind": kind, "fr": f"{name} ({self.fr})", "light": light}
        if base:
            entry["base"] = base
        if kind == "soil":
            entry["under"] = self.under
        self.blocks.append(entry)
        return full

    def texture(self, name, img):
        path = ASSETS / f"textures/block/{name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path)

    # ---- les blocs

    def rock(self, suffix, name, base, style, accent=None, slab=True):
        full = self.add(suffix, "rock", name)
        self.texture(full, rock_texture(self.rng, rgb(base), style, rgb(accent) if accent else None))
        self.rocks.append(full)
        if slab:
            piece = self.add(suffix + "_slab", "slab", "Dalle : " + name.lower(), base=full)
            self.slabs.append(piece)
        return full

    def soil(self, suffix, name, colours, under=0x86603F, fringe_=True, **ignored):
        full = self.add(suffix, "soil", name)
        cols = [rgb(c) for c in colours]
        # assez proche du sol principal de l'ile pour que les taches se fondent
        cols = [mix(c, self.main, 0.45) for c in cols]
        top = ground(self.rng, cols)
        self.texture(full + "_top", top)
        self.texture(full + "_overlay", fringe(self.rng, top))
        self.soils.append(full)
        return full

    def leaves(self, suffix, name, colours, style="feuille", light=0):
        full = self.add(suffix, "leaves", name, light)
        self.texture(full, leaf_texture(self.rng, [rgb(c) for c in colours], style))
        return full

    def log(self, suffix, name, bark, style="ecorce"):
        full = self.add(suffix, "log", name)
        side, end = log_texture(self.rng, rgb(bark), style)
        self.texture(full, side)
        self.texture(full + "_top", end)
        return full

    def pole(self, suffix, name, bark):
        full = self.add(suffix, "pole", name)
        side, end = log_texture(self.rng, rgb(bark), "bambou")
        self.texture(full, side)
        self.texture(full + "_top", end)
        return full

    def cap(self, suffix, name, base, spot, light=0):
        full = self.add(suffix, "cube", name, light)
        self.texture(full, cap_texture(self.rng, rgb(base), rgb(spot)))
        return full

    def ice(self, suffix, name, base, light=0):
        full = self.add(suffix, "cube", name, light)
        self.texture(full, ice_texture(self.rng, rgb(base)))
        return full

    def carpet(self, suffix, name, colours, style, under=True, open_=0):
        full = self.add(suffix, "carpet", name)
        self.texture(full, carpet_texture(self.rng, [rgb(c) for c in colours], style))
        if under:
            self.cover["under"].append([full, 3])
        if open_:
            self.cover["open"].append([full, open_])
        return full

    def flower(self, suffix, name, style, petal, centre, weight=2, light=0, meadow=True, open_=0):
        full = self.add(suffix, "flower", name, light)
        self.texture(full, plant_texture(self.rng, style, rgb(petal), rgb(centre)))
        if meadow:
            self.cover["meadow"].append([full, weight])
        if open_:
            self.cover["open"].append([full, open_])
        return full

    def tuft(self, suffix, name, style, colour, tip, open_=4, under=1, light=0):
        full = self.add(suffix, "tuft", name, light)
        self.texture(full, plant_texture(self.rng, style, rgb(colour), rgb(tip), stem=rgb(colour)))
        if open_:
            self.cover["open"].append([full, open_])
        if under:
            self.cover["under"].append([full, under])
        return full

    def tall(self, suffix, name, style, petal, centre, meadow=2, open_=0, under=0, light=0):
        full = self.add(suffix, "tall", name, light)
        low, high = tall_textures(self.rng, style, rgb(petal), rgb(centre))
        self.texture(full + "_bottom", low)
        self.texture(full + "_top", high)
        for where, weight in (("meadow", meadow), ("open", open_), ("under", under)):
            if weight:
                self.cover[where].append([full, weight])
        return full

    def hanging(self, colour, bud=None, light=0):
        full = self.add("liane", "vine", "Liane", light)
        self.texture(full, vine_texture(self.rng, rgb(colour), rgb(bud) if bud else None))
        self.vine = full
        return full

    # ---- les arbres

    def tree(self, shape, log, leaves, tries=4, chance=0.6, spacing=8, low=6, high=10):
        self.trees.append({"shape": shape, "log": log, "leaves": leaves, "tries": tries, "chance": chance,
                           "spacing": spacing, "min": low, "max": high})

    def base(self, kind):
        """Le bloc de base de l'ile (sol, tronc, feuillage), deja genere par world.py."""
        return f"{self.key}_{kind}"

    def common(self, pebble=(0x8E8A86, 0x6E6A68), mossy=True):
        self.carpet("cailloux", "Petits cailloux", pebble, "cailloux", under=False, open_=1)


# --------------------------------------------------------------------------- les 16 iles de l'image

def desert(p):
    p.soil("sable_clair", "Sable clair", (0xEBD9A8, 0xF3E4B8, 0xE4CE98), under=0xCBAA72)
    p.soil("sable_craquele", "Terre craquelée", (0xD2B47C, 0xDCC08A, 0xC4A26C), under=0xB89460)
    p.rock("gres", "Grès stratifié", 0xD9BC84, "strates")
    p.rock("gres_ocre", "Grès ocre", 0xC69A62, "strates")
    p.rock("roche", "Roche des dunes", 0xAE9678, "fissures")
    cactus = p.log("cactus", "Grand cactus", 0x6C7438, "cactus")
    dead = p.log("bois_mort", "Bois sec", 0x7A5C3C)
    olive = p.leaves("epineux", "Feuillage épineux", (0x5C6A2C, 0x78843A, 0x9A9C50), "aiguille")
    p.tree("epineux", dead, [olive], tries=1, chance=0.55, spacing=9, low=2, high=5)
    p.tree("epineux", p.base("log"), [p.base("leaves"), olive], tries=1, chance=0.07, spacing=14, low=5, high=8)
    p.tree("cactus", cactus, [cactus], tries=1, chance=0.3, spacing=7, low=3, high=7)
    p.tree("aiguille", p.rocks[0], [p.rocks[1]], tries=1, chance=0.12, spacing=12, low=3, high=8)
    p.tuft("herbe_seche", "Herbe sèche", "herbe", 0xA8924C, 0xD2BC72, open_=3)
    p.tuft("buisson_sec", "Buisson sec", "epines", 0x7A5A34, 0xA88450, open_=3)
    p.tuft("broussaille", "Broussaille", "buisson", 0x76803A, 0xA6A45C, open_=2)
    p.flower("fleur_cactus", "Fleur de cactus", "boule", 0xE8508C, 0xFFD24C, weight=1)
    p.flower("immortelle", "Immortelle", "marguerite", 0xF2C438, 0xB8761C, weight=1)
    p.common((0xC8AA76, 0x9C825C))
    p.carpet("sable_ride", "Sable ridé", (0xD8BE86, 0xF4E8C2), "neige", under=False, open_=1)
    p.cover.update(open_density=0.09, under_density=0.25, meadow_density=0.06, meadow_cut=0.55)
    p.boulders, p.fallen, p.cliff = 0.7, 0.12, 2


def cerisiers(p):
    p.soil("herbe_tendre", "Herbe tendre", (0x6E9A40, 0x80AC48, 0x92B850))
    p.soil("tapis_rose", "Herbe aux pétales", (0x8C9C58, 0x98A460, 0x849450))
    p.rock("roche", "Roche claire", 0x9A8E90, "fissures")
    p.rock("roche_moussue", "Roche moussue", 0x8C8488, "mousse", 0x6E9C3C)
    pink = p.base("leaves")
    deep = p.leaves("fleurs_magenta", "Fleurs magenta", (0xC45CA4, 0xE07CC0, 0xF09CD4), "petale")
    pale = p.leaves("fleurs_pales", "Fleurs pâles", (0xF0AEDA, 0xFCCCEA, 0xFFE8F6), "petale")
    lilac = p.leaves("fleurs_lilas", "Fleurs lilas", (0xB880CC, 0xD29CE0, 0xECC0F0), "petale")
    log = p.base("log")
    p.tree("cerisier", log, [pink, pale, deep], tries=2, chance=0.7, spacing=12, low=5, high=8)
    p.tree("cerisier", log, [deep, pink, lilac], tries=1, chance=0.45, spacing=12, low=6, high=10)
    p.tree("cerisier", log, [lilac, pink, pale], tries=1, chance=0.25, spacing=11, low=4, high=7)
    p.tree("buisson", log, [pale, pink], tries=3, chance=0.35, spacing=4, low=1, high=2)
    p.carpet("petales", "Tapis de pétales", (0xF2B8DE, 0xE080C4, 0xFCDCF0), "petales", under=True, open_=4)
    p.carpet("petales_magenta", "Pétales magenta", (0xC861AC, 0xE080C4), "petales", under=True, open_=1)
    p.flower("primevere", "Primevère rose", "marguerite", 0xF088C8, 0xFFE070)
    p.flower("blanche", "Fleur de neige rose", "marguerite", 0xFCEAF6, 0xF0B040)
    p.flower("clochette", "Clochette mauve", "clochette", 0xB478D0, 0xE8C8F4)
    p.flower("tulipe", "Tulipe fuchsia", "tulipe", 0xE0489C, 0xF890C4)
    p.tuft("herbe", "Herbe fine", "herbe", 0x6C9838, 0x9CC456, open_=5)
    p.tuft("buisson", "Buisson fleuri", "buisson", 0x5E8C38, 0xF4A8D4, open_=1, under=2)
    p.hanging(0xD878B8, 0xFCDCF0)
    p.common((0xA49A9C, 0x7E7478))
    p.cover.update(open_density=0.34, under_density=0.55, meadow_density=0.6, meadow_cut=0.05)
    p.boulders, p.fallen = 0.2, 0.08


def champignons(p):
    p.soil("mycelium_rouge", "Mycélium rouge", (0x7A3440, 0x8E3C46, 0x6A3244))
    p.soil("mousse", "Mousse sombre", (0x46602C, 0x586E30, 0x6A3A48))
    p.rock("roche", "Roche à spores", 0x6E6468, "mousse", 0x8A2C3C)
    p.rock("roche_grise", "Roche grise", 0x84807E, "fissures")
    stem = p.log("pied", "Grand pied gris", 0xB0A89C, "pied")
    red = p.cap("chapeau_rouge", "Chapeau rouge", 0xBE1E20, 0xF2E8DC)
    dark = p.cap("chapeau_cramoisi", "Chapeau cramoisi", 0x92121E, 0xE4CCC4)
    gills = p.leaves("lamelles", "Lamelles", (0x8A6A62, 0xA88A7E, 0xC8AC9C), "aiguille")
    p.tree("champignon", stem, [red, gills], tries=2, chance=0.6, spacing=13, low=11, high=17)
    p.tree("champignon", stem, [red, gills], tries=1, chance=0.3, spacing=14, low=20, high=28)
    p.tree("champignon", stem, [dark, gills], tries=1, chance=0.4, spacing=9, low=4, high=8)
    p.tree("buisson", p.base("log"), [p.leaves("ronces_rouges", "Ronces rouges", (0x7A1A24, 0xA4242C, 0xC8383A))], tries=4,
           chance=0.45, spacing=4, low=1, high=2)
    p.carpet("spores", "Tapis de spores", (0xB02830, 0x7C2048, 0xE05048), "petales", under=True, open_=3)
    p.flower("amanite", "Petites amanites", "champignon", 0xD02424, 0xF4ECDC, weight=3, open_=2)
    p.flower("pourpre", "Champignons pourpres", "champignon", 0x7C3CA0, 0xD8A8F0, weight=2)
    p.flower("lys_sang", "Lys sanglant", "etoile", 0xD8262C, 0xFFC850)
    p.flower("epi_rouge", "Épi carmin", "epi", 0xC41C30, 0xF45858)
    p.tuft("herbe_rouge", "Herbe rouge", "herbe", 0x8C2830, 0xD04844, open_=4)
    p.tuft("fougere_pourpre", "Fougère pourpre", "fougere", 0x8A2C5C, 0x501830, open_=2, under=2)
    p.tuft("buisson_baies", "Buisson à baies", "buisson", 0x46602C, 0xE83838, open_=2, under=2)
    p.tall("grande_herbe", "Grandes herbes rouges", "herbes", 0x84242C, 0xD85040, meadow=1, open_=1)
    p.hanging(0x8A2838, 0xF08068)
    p.common()
    p.cover.update(open_density=0.48, under_density=0.55, meadow_density=0.55, meadow_cut=0.2)
    p.boulders, p.fallen = 0.35, 0.2


def neige(p):
    p.soil("neige_fraiche", "Neige fraîche", (0xF4F8FF, 0xE8F0FC, 0xFCFEFF), under=0x8A7A70)
    p.soil("neige_herbe", "Neige et herbes", (0xDCE6F0, 0x8C9C78, 0xF0F6FF, 0xC8D4DC))
    p.rock("roche_enneigee", "Roche enneigée", 0x7C7C84, "neige", 0xF0F6FF)
    p.rock("roche", "Roche des cimes", 0x8A8076, "strates")
    p.rock("glace_roche", "Roche gelée", 0x8CA0BC, "fissures")
    dark = p.leaves("sapin_sombre", "Aiguilles sombres", (0x1E4236, 0x2C5846, 0x3C6E56), "aiguille")
    snowy = p.leaves("sapin_enneige", "Aiguilles enneigées", (0x6A9488, 0xD8E8F0, 0xFAFDFF), "aiguille")
    log = p.base("log")
    p.tree("sapin", log, [dark, snowy], tries=2, chance=0.65, spacing=10, low=9, high=16)
    p.tree("sapin", log, [p.base("leaves"), snowy], tries=2, chance=0.4, spacing=9, low=16, high=24)
    p.tree("sapin", log, [dark, snowy], tries=2, chance=0.35, spacing=5, low=3, high=6)
    p.carpet("poudreuse", "Poudreuse", (0xF8FCFF, 0xDCE8F8), "neige", under=True, open_=3)
    p.tuft("herbe_givree", "Herbe givrée", "herbe", 0x8C9C84, 0xEAF4FC, open_=3)
    p.tuft("brindilles", "Brindilles gelées", "epines", 0x6C5C50, 0xE8F0F8, open_=1)
    p.tuft("buisson_givre", "Buisson givré", "buisson", 0x3C6454, 0xF4FAFF, open_=2, under=2)
    p.flower("perce_neige", "Perce-neige", "clochette", 0xFAFDFF, 0x9CC8F0, weight=2)
    p.flower("givre_bleu", "Étoile de givre", "etoile", 0x84BCF4, 0xF0FAFF, weight=1)
    p.flower("cristal_glace", "Cristaux de glace", "cristal", 0x98CCF8, 0xE8F8FF, weight=1, open_=1)
    p.common((0x9C9CA4, 0xE8EEF8))
    p.cover.update(open_density=0.16, under_density=0.3, meadow_density=0.14, meadow_cut=0.4)
    p.boulders, p.fallen, p.cliff = 0.55, 0.15, 2


def automne(p):
    p.soil("herbe_doree", "Herbe dorée", (0xA8842C, 0xBC9A34, 0x8C7A2C))
    p.soil("humus", "Humus roux", (0x8A4C20, 0xA05C24, 0x6E4420))
    p.rock("roche", "Roche rousse", 0x8C7462, "mousse", 0xA8741C)
    orange = p.base("leaves")
    yellow = p.leaves("jaune", "Feuillage jaune", (0xC89018, 0xE4AC24, 0xF8CC40))
    red = p.leaves("rouge", "Feuillage rouge", (0x8C2414, 0xB03818, 0xD05020))
    amber = p.leaves("ambre", "Feuillage ambré", (0xA85410, 0xC86C14, 0xE4881C))
    olive = p.leaves("olive", "Feuillage olive", (0x6C6C1C, 0x8C8424, 0xAC9C30))
    log = p.base("log")
    p.tree("rond", log, [orange, amber, red], tries=4, chance=0.65, spacing=6, low=6, high=11)
    p.tree("rond", log, [yellow, amber, olive], tries=3, chance=0.55, spacing=6, low=5, high=10)
    p.tree("rond", log, [red, orange, amber], tries=2, chance=0.45, spacing=7, low=9, high=15)
    p.tree("buisson", log, [olive, yellow], tries=5, chance=0.55, spacing=3, low=1, high=2)
    p.carpet("feuilles_rousses", "Feuilles rousses", (0xC86C14, 0xB03818, 0x8C4C18), "feuilles", under=True, open_=3)
    p.carpet("feuilles_dorees", "Feuilles dorées", (0xE4AC24, 0xC89018, 0xF8CC40), "feuilles", under=True, open_=2)
    p.tuft("herbe_seche", "Herbe d'or", "herbe", 0xB89428, 0xF0C848, open_=5)
    p.tuft("fougere_rousse", "Fougère rousse", "fougere", 0xC06418, 0x7C3810, open_=2, under=2)
    p.tuft("buisson_rouge", "Buisson rouge", "buisson", 0xA03418, 0xF09030, open_=2, under=2)
    p.flower("aster", "Aster", "marguerite", 0xF0A020, 0x8C3810)
    p.flower("dahlia", "Dahlia rouge", "boule", 0xC43418, 0xF4A030)
    p.flower("bolet", "Bolets", "champignon", 0x9C5C24, 0xD8B078, weight=1, open_=1)
    p.hanging(0xB86418)
    p.common((0x9C8474, 0x74604C))
    p.cover.update(open_density=0.42, under_density=0.6, meadow_density=0.3, meadow_cut=0.3)
    p.boulders, p.fallen = 0.25, 0.3


def volcan(p):
    p.soil("cendre_rousse", "Cendre rousse", (0x6E4A34, 0x8A5424, 0x4E403C), under=0x4C4448)
    p.soil("gravier_noir", "Gravier volcanique", (0x3C383C, 0x4C484C, 0x2C282C), under=0x383438)
    p.rock("basalte", "Basalte déchiqueté", 0x4C4A52, "fissures")
    p.rock("basalte_clair", "Basalte clair", 0x6A666C, "strates")
    p.rock("obsidienne_braise", "Roche à braises", 0x383034, "mousse", 0xC4581C)
    orange = p.leaves("orange", "Feuillage cuivré", (0x8C420C, 0xB25A10, 0xD87618))
    brown = p.leaves("brun", "Feuillage brûlé", (0x54340C, 0x744814, 0x945C1C))
    log = p.base("log")
    p.tree("noueux", log, [orange, brown, p.base("leaves")], tries=4, chance=0.55, spacing=8, low=6, high=11)
    p.tree("noueux", log, [brown, orange, brown], tries=2, chance=0.45, spacing=8, low=10, high=16)
    p.tree("aiguille", p.rocks[0], [p.rocks[1]], tries=2, chance=0.3, spacing=9, low=5, high=14)
    p.tree("buisson", log, [orange, brown], tries=3, chance=0.4, spacing=4, low=1, high=2)
    p.carpet("feuilles_brulees", "Feuilles brûlées", (0xB25A10, 0x744814, 0x8C420C), "feuilles", under=True, open_=3)
    p.carpet("braises", "Braises", (0xF07818, 0x3C2C28, 0x2C2428), "cailloux", under=False, open_=1)
    p.tuft("herbe_cuivre", "Herbe cuivrée", "herbe", 0x8C5418, 0xD8841C, open_=4)
    p.tuft("ronces", "Ronces noires", "epines", 0x2C2420, 0xE86014, open_=2)
    p.tuft("buisson_braise", "Buisson de braise", "buisson", 0x6C3410, 0xF8A020, open_=2, under=1)
    p.flower("fleur_lave", "Fleur de lave", "etoile", 0xF85414, 0xFFC830, weight=2, light=8)
    p.common((0x5C585C, 0x38343C))
    p.cover.update(open_density=0.2, under_density=0.5, meadow_density=0.1, meadow_cut=0.45)
    p.boulders, p.fallen, p.cliff = 0.75, 0.2, 2


def cristal(p):
    p.soil("neige_bleue", "Neige bleutée", (0xE4ECFC, 0xD4E0F8, 0xF4F8FF), under=0x8C9CC0)
    p.soil("givre", "Sol gelé", (0xB8C8EC, 0xCCD8F4, 0xA8B8E0), under=0x8C9CC0)
    p.rock("roche_gelee", "Roche gelée", 0x8494C0, "neige", 0xF0F6FF)
    pale = p.ice("glace_claire", "Glace claire", 0xC0DCF8, light=3)
    blue = p.ice("glace_bleue", "Glace bleue", 0x8CB8F0, light=2)
    deep = p.ice("glace_profonde", "Glace profonde", 0x6C90DC)
    violet = p.ice("glace_lilas", "Glace lilas", 0xA89CE8, light=4)
    p.tree("glace", blue, [blue, pale], tries=1, chance=0.5, spacing=15, low=18, high=32)
    p.tree("glace", deep, [deep, blue], tries=1, chance=0.14, spacing=18, low=32, high=46)
    p.tree("glace", pale, [pale, violet], tries=2, chance=0.35, spacing=7, low=4, high=10)
    frost = p.leaves("sapin_givre", "Sapin de givre", (0x7CA8C0, 0xD4E8F4, 0xF8FCFF), "aiguille")
    p.tree("sapin", p.base("log"), [frost, p.base("leaves")], tries=1, chance=0.35, spacing=8, low=8, high=14)
    p.carpet("eclats", "Éclats de glace", (0xC0DCF8, 0x8CB8F0, 0xFFFFFF), "cailloux", under=True, open_=2)
    p.carpet("poudreuse", "Poudre de givre", (0xF8FCFF, 0xD4E4FC), "neige", under=True, open_=3)
    p.flower("pointe_cristal", "Pointe de cristal", "cristal", 0x8CC4F8, 0xE4F6FF, weight=3, light=7, open_=1)
    p.flower("pointe_lilas", "Cristal lilas", "cristal", 0xB89CF0, 0xF4E8FF, weight=1, light=8)
    p.tuft("herbe_gel", "Herbe de gel", "herbe", 0x94B4DC, 0xF0FAFF, open_=2)
    p.common((0xB8C4E4, 0x8C9CC8))
    p.cover.update(open_density=0.14, under_density=0.3, meadow_density=0.15, meadow_cut=0.35)
    p.boulders, p.fallen = 0.45, 0.0


def lucioles(p):
    p.soil("mousse_azur", "Mousse azur", (0x2C6850, 0x387C5C, 0x245C54))
    p.soil("mousse_lueur", "Mousse à lueurs", (0x2C7468, 0x3CA494, 0x286054, 0x78E8D0))
    p.rock("roche_azur", "Roche azurée", 0x50707C, "mousse", 0x3CB4B0)
    teal = p.leaves("turquoise", "Feuillage turquoise", (0x34A8AE, 0x50C8C8, 0x7CE4DC), light=6)
    bright = p.leaves("menthe", "Feuillage menthe", (0x5CC8C4, 0x88E4D8, 0xBCF8EC), light=8)
    deep = p.leaves("abysse", "Feuillage profond", (0x1E7884, 0x2C9AA0, 0x40B8B8), light=3)
    log = p.log("tronc", "Tronc ambré", 0x6C4832)
    p.tree("etage", log, [teal, bright, deep], tries=2, chance=0.65, spacing=10, low=6, high=11)
    p.tree("etage", log, [bright, teal, teal], tries=1, chance=0.45, spacing=11, low=15, high=23)
    p.tree("etage", p.base("log"), [p.base("leaves"), teal, bright], tries=2, chance=0.35, spacing=6, low=3, high=6)
    p.tree("buisson", log, [deep, teal], tries=4, chance=0.45, spacing=4, low=1, high=2)
    p.carpet("petales_azur", "Pétales azur", (0x54C8C4, 0x98ECDC, 0xD0FCF4), "petales", under=True, open_=3)
    p.flower("lueur_bleue", "Lueur bleue", "boule", 0x78F0F4, 0xE8FFFF, weight=3, light=12, open_=1)
    p.flower("campanule", "Campanule des lucioles", "clochette", 0x58B4F8, 0xD4F4FF, weight=2, light=9)
    p.flower("etoile_eau", "Étoile d'eau", "marguerite", 0xD8FCF8, 0x40E0D0, weight=2, light=7)
    p.flower("champi_lueur", "Champignons lumineux", "champignon", 0x38C8D8, 0xD8FFFC, weight=1, light=10, open_=1)
    p.tuft("herbe_azur", "Herbe azur", "herbe", 0x2C8C78, 0x7CF0D0, open_=5, light=3)
    p.tuft("fougere_bleue", "Fougère bleue", "fougere", 0x34A0A8, 0x1C5C68, open_=2, under=2)
    p.hanging(0x3CB8B4, 0xE0FFF8, light=9)
    p.common((0x60808C, 0x3C5C68))
    p.cover.update(open_density=0.4, under_density=0.55, meadow_density=0.45, meadow_cut=0.15)
    p.boulders, p.fallen = 0.25, 0.2


def arc_en_ciel(p):
    p.soil("prairie", "Prairie arc-en-ciel", (0x5C9440, 0x70A848, 0x84B450))
    p.soil("prairie_fleurie", "Prairie semée", (0x68A048, 0xD890C8, 0x78AC4C, 0xF0D060, 0x9C8CE0))
    p.rock("roche", "Roche nacrée", 0xB0A8BC, "mousse", 0x8CC878)
    stem = p.base("log")
    colours = [f"{p.key}_leaves_{name}" for name in ("rose", "turquoise", "bleu", "orange", "violet", "rouge")]
    for index, colour in enumerate(colours):
        other = colours[(index + 1) % len(colours)]
        p.tree("pastel", stem, [colour, other], tries=1, chance=0.75, spacing=6, low=3, high=7)
    p.tree("pastel", stem, [colours[0], colours[4]], tries=1, chance=0.45, spacing=9, low=10, high=16)
    p.tree("buisson", stem, [p.base("leaves"), colours[0]], tries=3, chance=0.4, spacing=4, low=1, high=2)
    p.carpet("confettis", "Tapis de pétales mêlés", (0xF078BC, 0xF8D048, 0x78C8F8, 0xB488F0, 0xFFFFFF), "petales", under=True,
             open_=3)
    for suffix, name, style, petal, centre in (
            ("rose", "Fleur rose", "marguerite", 0xF878C0, 0xFFE860), ("jaune", "Bouton d'or", "boule", 0xF8CC28, 0xFFF4A0),
            ("bleue", "Fleur bleue", "clochette", 0x5C90F0, 0xC8E0FF), ("violette", "Fleur violette", "epi", 0x9C5CE0, 0xD8B0FF),
            ("orange", "Fleur orange", "tulipe", 0xF88830, 0xFFC060), ("blanche", "Fleur blanche", "etoile", 0xFCFCFF, 0xF8C840),
            ("rouge", "Coquelicot", "boule", 0xE83848, 0x40202C)):
        p.flower(suffix, name, style, petal, centre, weight=2, open_=1)
    p.tuft("herbe", "Herbe tendre", "herbe", 0x5C9C3C, 0xA8D860, open_=4)
    p.tall("lupin_rose", "Grand lupin rose", "lupin", 0xF070B8, 0xFFC0E0, meadow=1)
    p.common((0xC0B8CC, 0x9890A8))
    p.cover.update(open_density=0.7, under_density=0.6, meadow_density=0.85, meadow_cut=-0.3)
    p.boulders, p.fallen = 0.15, 0.04


def aube(p):
    p.soil("prairie", "Prairie verte", (0x5C8C2C, 0x6C9C30, 0x7CAC38))
    p.soil("prairie_seche", "Prairie mûre", (0x84942C, 0x98A434, 0x6C8C2C))
    p.soil("sentier", "Terre battue", (0x8C7044, 0x9C8050, 0x748038))
    p.rock("roche", "Roche grise", 0x8C8C86, "fissures")
    p.rock("roche_moussue", "Roche moussue", 0x848880, "mousse", 0x5C8C28)
    green = p.base("leaves")
    deep = p.leaves("sombre", "Feuillage profond", (0x2C5416, 0x3C6C1C, 0x4C8424))
    fresh = p.leaves("tendre", "Feuillage tendre", (0x5C8C20, 0x74A828, 0x94C438))
    log = p.base("log")
    p.tree("rond", log, [green, deep, fresh], tries=1, chance=0.6, spacing=11, low=5, high=9)
    p.tree("etage", log, [deep, green, green], tries=1, chance=0.3, spacing=14, low=10, high=16)
    p.tree("buisson", log, [green, deep], tries=3, chance=0.5, spacing=6, low=1, high=3)
    p.tree("buisson", log, [fresh, green], tries=3, chance=0.35, spacing=4, low=1, high=1)
    p.flower("paquerette", "Pâquerette", "marguerite", 0xFCFCF4, 0xF8C428, weight=4, open_=1)
    p.flower("rosee", "Fleur de rosée", "boule", 0xF4ECF8, 0xE8A8D0, weight=2)
    p.flower("bouton_or", "Bouton d'or", "etoile", 0xF8D028, 0xE88818, weight=1)
    p.flower("myosotis", "Myosotis", "boule", 0x78A8F0, 0xF8F0A0, weight=1)
    p.tuft("herbe", "Herbe folle", "herbe", 0x548C28, 0x9CC444, open_=8)
    p.tuft("trefle", "Buisson bas", "buisson", 0x447420, 0xE8E8C0, open_=2, under=2)
    p.tuft("fougere", "Fougère des prés", "fougere", 0x5C9C30, 0x346018, open_=1, under=2)
    p.carpet("feuilles", "Feuilles tombées", (0x6C8C24, 0x8C9430, 0x54741C), "feuilles", under=True)
    p.common((0x94948C, 0x6C6C68))
    p.cover.update(open_density=0.45, under_density=0.5, meadow_density=0.5, meadow_cut=0.2)
    p.boulders, p.fallen = 0.3, 0.1


def jungle_commune(p, leaf_base):
    """Ce que partagent les iles de jungle de l'image."""
    p.rock("roche", "Roche de jungle", 0x7C8078, "mousse", 0x487824)
    p.rock("falaise", "Falaise grise", 0x8C8C88, "strates")
    dark = p.leaves("sombre", "Feuillage de jungle", (0x1C460E, 0x2C5C14, 0x3C741C))
    fresh = p.leaves("clair", "Feuillage clair", (0x447818, 0x5C9420, 0x7CB02C))
    p.carpet("litiere", "Litière de jungle", (0x54581C, 0x6C6420, 0x3C5018), "feuilles", under=True, open_=1)
    p.tuft("herbe", "Herbe de jungle", "herbe", 0x387018, 0x74AC2C, open_=6, under=3)
    p.tuft("fougere", "Fougère", "fougere", 0x448C20, 0x245410, open_=4, under=3)
    p.tuft("buisson", "Sous-bois", "buisson", 0x2C6014, 0x84B434, open_=2, under=2)
    p.tall("grande_fougere", "Grande fougère", "herbes", 0x2C6416, 0x68A428, meadow=1, open_=1, under=1)
    return dark, fresh


def foudre(p):
    p.soil("mousse", "Mousse détrempée", (0x3C6420, 0x487424, 0x34581C))
    p.soil("boue", "Boue fertile", (0x54482C, 0x485C24, 0x64542C))
    dark, fresh = jungle_commune(p, None)
    log = p.log("tronc", "Tronc de jungle orageuse", 0x6C4828)
    p.tree("jungle", log, [dark, fresh], tries=1, chance=0.5, spacing=12, low=16, high=25)
    p.tree("etage", log, [dark, fresh, dark], tries=3, chance=0.55, spacing=7, low=9, high=15)
    p.tree("rond", log, [fresh, dark, dark], tries=3, chance=0.6, spacing=6, low=4, high=8)
    p.tree("buisson", p.base("log"), [p.base("leaves"), dark], tries=1, chance=0.25, spacing=8, low=1, high=2)
    p.tree("buisson", log, [dark, fresh], tries=4, chance=0.5, spacing=3, low=1, high=2)
    p.flower("eclair", "Fleur d'éclair", "etoile", 0xF8E838, 0xFFFFD0, weight=2, light=10, open_=1)
    p.flower("orchidee", "Orchidée d'orage", "clochette", 0x78A0F8, 0xE8F0FF, weight=1, light=6)
    p.hanging(0x447C20, 0xF8E858)
    p.common()
    p.cover.update(open_density=0.55, under_density=0.55, meadow_density=0.12, meadow_cut=0.45)
    p.boulders, p.fallen, p.cliff = 0.35, 0.3, 2


def geants(p):
    p.soil("mousse", "Mousse des géants", (0x4C7428, 0x5C842C, 0x40682C))
    p.soil("racines", "Terre aux racines", (0x6C5030, 0x58682C, 0x7C5C34))
    dark, fresh = jungle_commune(p, None)
    log = p.base("log")
    p.tree("jungle", log, [p.base("leaves"), dark], tries=2, chance=0.6, spacing=12, low=22, high=36)
    p.tree("jungle", log, [dark, fresh], tries=2, chance=0.45, spacing=10, low=13, high=20)
    p.tree("rond", log, [dark, p.base("leaves"), fresh], tries=4, chance=0.55, spacing=6, low=4, high=8)
    p.tree("buisson", log, [fresh, dark], tries=5, chance=0.55, spacing=3, low=1, high=3)
    p.flower("marguerite", "Marguerite des ruines", "marguerite", 0xF4F4E8, 0xF0B828, weight=3, open_=1)
    p.flower("soleil", "Petit soleil", "etoile", 0xF8C830, 0xE87818, weight=1)
    p.hanging(0x4C8424)
    p.common((0x8C9084, 0x646C5C))
    p.cover.update(open_density=0.55, under_density=0.55, meadow_density=0.2, meadow_cut=0.4)
    p.boulders, p.fallen, p.cliff = 0.65, 0.25, 2


def prehistoire(p):
    p.soil("mousse", "Mousse ancienne", (0x3C681C, 0x4C7820, 0x58702C))
    p.soil("vase", "Vase ancienne", (0x5C4C2C, 0x6C5C30, 0x4C5C24))
    dark, fresh = jungle_commune(p, None)
    log = p.base("log")
    p.tree("jungle", log, [dark, p.base("leaves")], tries=2, chance=0.55, spacing=11, low=17, high=28)
    p.tree("etage", log, [p.base("leaves"), dark, fresh], tries=3, chance=0.5, spacing=7, low=8, high=14)
    p.tree("rond", log, [dark, fresh, p.base("leaves")], tries=4, chance=0.6, spacing=5, low=4, high=8)
    p.tree("buisson", log, [dark, fresh], tries=5, chance=0.6, spacing=3, low=1, high=3)
    p.flower("pourpre", "Fleur des origines", "boule", 0xA84CA0, 0xF0A0E0, weight=2)
    p.flower("trompette", "Trompette ancienne", "clochette", 0xE87838, 0xFFD890, weight=1)
    p.tuft("prele", "Prêle géante", "epi", 0x5C8C2C, 0x94B44C, open_=2, under=1)
    p.hanging(0x3C741C, 0x9CC440)
    p.common()
    p.cover.update(open_density=0.62, under_density=0.62, meadow_density=0.1, meadow_cut=0.45)
    p.boulders, p.fallen = 0.35, 0.35


def corail(p):
    p.soil("mousse", "Herbe des falaises", (0x54802C, 0x649030, 0x487028), under=0x80807C)
    p.soil("caillasse", "Sol rocailleux", (0x8C9080, 0x647C38, 0x9C9C90), under=0x80807C)
    p.rock("falaise", "Falaise blanche", 0x9C9C98, "strates")
    p.rock("falaise_sombre", "Falaise sombre", 0x74767A, "fissures")
    p.rock("falaise_moussue", "Falaise moussue", 0x8C8E88, "mousse", 0x4C7C28)
    dark = p.leaves("sombre", "Feuillage des gorges", (0x1E4A14, 0x2E601C, 0x427A24))
    fresh = p.leaves("clair", "Feuillage des berges", (0x40741C, 0x589024, 0x78AC30))
    log = p.log("tronc", "Tronc des gorges", 0x6C5034)
    p.tree("etage", log, [dark, fresh, dark], tries=2, chance=0.45, spacing=9, low=8, high=14)
    p.tree("rond", log, [dark, fresh, p.base("leaves")], tries=4, chance=0.65, spacing=5, low=4, high=9)
    p.tree("rond", p.base("log"), [p.base("leaves"), fresh, dark], tries=1, chance=0.35, spacing=8, low=6, high=10)
    p.tree("buisson", log, [dark, fresh], tries=6, chance=0.6, spacing=3, low=1, high=2)
    p.carpet("litiere", "Feuilles des gorges", (0x54681C, 0x6C7420, 0x3C5018), "feuilles", under=True)
    p.tuft("herbe", "Herbe des berges", "herbe", 0x44781C, 0x8CB838, open_=6, under=2)
    p.tuft("fougere", "Fougère des gorges", "fougere", 0x4C9424, 0x285C12, open_=3, under=3)
    p.tuft("buisson", "Arbuste", "buisson", 0x34681C, 0xC8D870, open_=2, under=2)
    p.flower("blanche", "Fleur des falaises", "marguerite", 0xF4F8F0, 0xE8C030, weight=2, open_=1)
    p.flower("bleue", "Fleur du torrent", "clochette", 0x58A0E8, 0xD0ECFF, weight=1)
    p.hanging(0x44802C, 0xE8F0C0)
    p.common((0xA0A09C, 0x707074))
    p.cover.update(open_density=0.45, under_density=0.5, meadow_density=0.2, meadow_cut=0.35)
    p.boulders, p.fallen, p.cliff = 0.35, 0.15, 2


def bambous(p):
    p.soil("bambouseraie", "Herbe de bambouseraie", (0x6C8C2C, 0x7C9C34, 0x5C7C28))
    p.soil("feuillage_sec", "Sol de feuilles de bambou", (0x8C8C34, 0x7C7C2C, 0xA49C44))
    p.rock("roche", "Roche de jade", 0x80887C, "mousse", 0x6C9C34)
    cane = p.base("log")
    ripe = p.log("canne_mure", "Bambou mûr", 0x84942C, "bambou")
    young = p.log("canne_tendre", "Bambou tendre", 0x6CA434, "bambou")
    leaf = p.base("leaves")
    light = p.leaves("pousses", "Jeunes feuilles", (0x6C9C24, 0x8CBC30, 0xB4D848), "palme")
    deep = p.leaves("ombre", "Feuilles d'ombre", (0x2C5C16, 0x3C741C, 0x549024), "palme")
    p.tree("buisson", cane, [deep, leaf], tries=2, chance=0.4, spacing=5, low=1, high=2)
    # les arbres-bambous depassent la foret
    jade = p.pole("arbre_jade", "Arbre-bambou de jade", 0x5C9A2C)
    gold = p.pole("arbre_dore", "Arbre-bambou doré", 0xB4A02C)
    dusk = p.pole("arbre_sombre", "Arbre-bambou sombre", 0x3C6C34)
    p.tree("arbre_bambou", jade, [leaf, light, deep], tries=2, chance=0.6, spacing=7, low=16, high=26)
    p.tree("arbre_bambou", gold, [light, leaf, young], tries=1, chance=0.45, spacing=8, low=13, high=21)
    p.tree("arbre_bambou", dusk, [deep, leaf, light], tries=1, chance=0.35, spacing=8, low=20, high=30)
    p.tree("bambou", ripe, [leaf, light, young], tries=16, chance=0.9, spacing=0, low=9, high=18)
    p.carpet("feuilles", "Feuilles de bambou tombées", (0xA8A438, 0x84942C, 0xC4BC54), "feuilles", under=True, open_=3)
    p.tuft("herbe", "Herbe haute", "herbe", 0x5C8C24, 0xA8C844, open_=5, under=2)
    p.tuft("fougere", "Fougère de jade", "fougere", 0x54A02C, 0x2C6014, open_=3, under=2)
    p.tuft("pousse", "Pousse de bambou", "epi", 0x7CA834, 0xC0D860, open_=2, under=1)
    p.flower("lotus", "Fleur de jade", "tulipe", 0xF8F8F0, 0xF4C8D8, weight=1)
    p.flower("pivoine", "Pivoine", "boule", 0xF098B0, 0xFFE0E8, weight=1)
    p.common((0x949C8C, 0x6C7464))
    p.cover.update(open_density=0.5, under_density=0.5, meadow_density=0.1, meadow_cut=0.45)
    p.boulders, p.fallen = 0.3, 0.05


def lions(p):
    p.soil("prairie", "Prairie des lions", (0x58882C, 0x689830, 0x7CA838))
    p.soil("prairie_sombre", "Prairie profonde", (0x487424, 0x58842C, 0x3C6820))
    p.rock("roche", "Rocher gris", 0x94948C, "fissures")
    p.rock("roche_moussue", "Rocher moussu", 0x8A8E84, "mousse", 0x648C2C)
    green = p.leaves("vert", "Feuillage vert", (0x34601A, 0x487C22, 0x60982C))
    log = p.base("log")
    p.tree("etage", log, [green, p.base("leaves"), green], tries=1, chance=0.35, spacing=12, low=7, high=13)
    p.tree("rond", log, [green, p.base("leaves"), green], tries=1, chance=0.15, spacing=12, low=5, high=8)
    p.tree("buisson", log, [green, p.base("leaves")], tries=2, chance=0.3, spacing=5, low=1, high=2)
    for suffix, name, petal, centre, weight in (("lupin_violet", "Lupin violet", 0x8840C8, 0xC890F8, 3),
                                                ("lupin_bleu", "Lupin bleu", 0x2C64D8, 0x80B4FF, 3),
                                                ("lupin_rouge", "Lupin rouge", 0xD02818, 0xFF7848, 3),
                                                ("lupin_jaune", "Lupin jaune", 0xF0B818, 0xFFE868, 2),
                                                ("lupin_rose", "Lupin rose", 0xE060A0, 0xFFB0D8, 1),
                                                ("lupin_blanc", "Lupin blanc", 0xE8E8F4, 0xFFFFFF, 1)):
        p.tall(suffix, name, "lupin", petal, centre, meadow=weight)
    for suffix, name, style, petal, centre in (("jaune", "Fleur dorée", "etoile", 0xF8D028, 0xF08818),
                                               ("bleue", "Bleuet", "boule", 0x3C7CE8, 0xA8D0FF),
                                               ("violette", "Violette", "marguerite", 0x9C54D8, 0xF8E060),
                                               ("blanche", "Marguerite", "marguerite", 0xF8F8F0, 0xF8C020),
                                               ("rouge", "Pavot", "boule", 0xE03420, 0x301818)):
        p.flower(suffix, name, style, petal, centre, weight=1, open_=1)
    p.tuft("herbe", "Herbe des lions", "herbe", 0x548C24, 0xB4C844, open_=7)
    p.tuft("fougere", "Fougère des rochers", "fougere", 0x5C9830, 0x305C18, open_=2, under=2)
    p.tall("grande_herbe", "Grande herbe", "herbes", 0x4C8420, 0x9CBC3C, meadow=1, open_=1)
    p.carpet("petales", "Pétales des champs", (0xC890F8, 0x80B4FF, 0xFFE868, 0xF8F8F0), "petales", under=True, open_=1)
    p.common((0x9C9C94, 0x74746C))
    p.cover.update(open_density=0.65, under_density=0.5, meadow_density=0.62, meadow_cut=-0.05)
    p.boulders, p.fallen = 0.45, 0.06


ISLANDS = {f.__name__: f for f in (desert, cerisiers, champignons, neige, automne, volcan, cristal, lucioles, arc_en_ciel,
                                    aube, foudre, geants, prehistoire, corail, bambous, lions)}


# --------------------------------------------------------------------------- ecriture

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def block_files(block):
    name, kind = block["name"], block["kind"]
    ref = f"{NS}:block/{name}"
    models = ASSETS / "models/block"
    states = ASSETS / f"blockstates/{name}.json"
    item = {"parent": ref}
    drop = {"type": "minecraft:item", "name": f"{NS}:{name}"}
    conditions = [{"condition": "minecraft:survives_explosion"}]

    if kind == "soil":
        soil_model(name, block["under"])
    elif kind == "pole":
        def box(low, high):
            faces = {face: {"texture": "#side"} for face in ("north", "south", "west", "east")}
            faces["up"] = {"texture": "#end"}
            faces["down"] = {"texture": "#end"}
            return {"from": low, "to": high, "faces": faces}
        # le fut, et un noeud en relief a la base de chaque troncon
        write(models / f"{name}.json", {"parent": "minecraft:block/block",
                                        "textures": {"side": ref, "end": f"{ref}_top", "particle": ref},
                                        "elements": [box([4, 0, 4], [12, 16, 12]), box([3.25, 0, 3.25], [12.75, 1.5, 12.75]),
                                                     box([3.5, 8, 3.5], [12.5, 9, 12.5])]})
    elif kind == "gelee":
        write(models / f"{name}.json", {"parent": "minecraft:block/cube_all", "render_type": "minecraft:translucent",
                                        "textures": {"all": ref}})
    elif kind in ("rock", "cube", "candy", "coral", "seasoil", "reefrock"):
        write(models / f"{name}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": ref}})
    elif kind == "log":
        write(models / f"{name}.json", {"parent": "minecraft:block/cube_column", "textures": {"end": f"{ref}_top", "side": ref}})
    elif kind == "leaves":
        write(models / f"{name}.json", {"parent": "minecraft:block/leaves", "render_type": "minecraft:cutout_mipped",
                                        "textures": {"all": ref}})
        conditions = [{"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}}]
    elif kind == "carpet":
        # a plat, sans tranche : pas de trait sombre autour de chaque bloc
        write(models / f"{name}.json", {"ambientocclusion": False, "render_type": "minecraft:cutout",
                                        "textures": {"all": ref, "particle": ref},
                                        "elements": [{"from": [0, 0.25, 0], "to": [16, 0.25, 16],
                                                      "faces": {"up": {"texture": "#all"}}}]})
    elif kind in ("flower", "tuft", "vine", "seaplant"):
        write(models / f"{name}.json", {"parent": "minecraft:block/cross", "render_type": "minecraft:cutout",
                                        "textures": {"cross": ref}})
    if kind in ("carpet", "flower", "tuft", "vine", "seaplant"):
        item = {"parent": "minecraft:item/generated", "textures": {"layer0": ref}}

    if kind == "slab":
        base = f"{NS}:block/{block['base']}"
        textures = {"bottom": base, "top": base, "side": base}
        write(models / f"{name}.json", {"parent": "minecraft:block/slab", "textures": textures})
        write(models / f"{name}_top.json", {"parent": "minecraft:block/slab_top", "textures": textures})
        write(states, {"variants": {"type=bottom": {"model": ref}, "type=top": {"model": f"{ref}_top"},
                                    "type=double": {"model": base}}})
    elif kind == "log":
        write(states, {"variants": {"axis=y": {"model": ref}, "axis=z": {"model": ref, "x": 90},
                                    "axis=x": {"model": ref, "x": 90, "y": 90}}})
    elif kind == "tall":
        for half, texture in (("lower", "bottom"), ("upper", "top")):
            write(models / f"{name}_{texture}.json", {"parent": "minecraft:block/cross", "render_type": "minecraft:cutout",
                                                      "textures": {"cross": f"{ref}_{texture}"}})
        write(states, {"variants": {"half=lower": {"model": f"{ref}_bottom"}, "half=upper": {"model": f"{ref}_top"}}})
        item = {"parent": "minecraft:item/generated", "textures": {"layer0": f"{ref}_top"}}
        conditions.append({"condition": "minecraft:block_state_property", "block": f"{NS}:{name}", "properties": {"half": "lower"}})
    elif kind == "carpet":
        write(states, turned(ref))
    elif kind != "soil":
        write(states, {"variants": {"": {"model": ref}}})

    write(ASSETS / f"models/item/{name}.json", item)
    write(DATA / NS / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [
        {"rolls": 1, "entries": [drop], "conditions": conditions}]})


PALETTES = {}


def generate(islands):
    """Cree les blocs et le fichier lu par le jeu. Renvoie les palettes."""
    by_key = {i["key"]: i for i in islands}
    PALETTES.clear()
    for key, build in ISLANDS.items():
        island = by_key[key]
        palette = Palette(key, island["fr"], island["under"], island["soil"])
        build(palette)
        PALETTES[key] = palette
        for block in palette.blocks:
            block_files(block)
    for block in sweets.entries() + sea.entries():
        block_files(block)
    write(ROOT / "onepiece_decor.json", {
        "blocks": [{k: b[k] for k in ("name", "kind", "light", "base") if k in b} for p in PALETTES.values() for b in p.blocks]
        + [{k: b[k] for k in ("name", "kind", "light")} for b in sweets.entries() + sea.entries()],
        "islands": {key: {"soil": p.base("soil"), "soils": p.soils, "rocks": p.rocks, "slabs": p.slabs, "vine": p.vine or "",
                          "cover": p.cover, "trees": p.trees, "boulders": p.boulders, "fallen": p.fallen, "cliff": p.cliff}
                    for key, p in PALETTES.items()}})
    return PALETTES


def names(*kinds):
    return [f"{NS}:{b['name']}" for p in PALETTES.values() for b in p.blocks if b["kind"] in kinds]


def lang():
    blocks = [b for p in PALETTES.values() for b in p.blocks] + sweets.entries() + sea.entries()
    return {f"block.{NS}.{b['name']}": (b["fr"], b.get("en") or b["name"].replace("_", " ").capitalize()) for b in blocks}
