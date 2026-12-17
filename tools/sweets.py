"""Les blocs des sucreries geantes de l'ile Bonbon. Les formes sont construites par world/Sweets.java."""
import math
import random

from PIL import Image

# nom, type, couleur, nom francais
BLOCKS = [
    ("sucrerie_blanc", "candy", (248, 244, 240), "Sucre blanc"),
    ("sucrerie_rouge", "candy", (222, 36, 62), "Sucre candi rouge"),
    ("sucrerie_rose", "candy", (255, 122, 178), "Glaçage rose"),
    ("sucrerie_orange", "candy", (255, 142, 36), "Sucre candi orange"),
    ("sucrerie_jaune", "candy", (255, 218, 62), "Sucre candi citron"),
    ("sucrerie_vert", "candy", (82, 204, 118), "Sucre candi menthe"),
    ("sucrerie_bleu", "candy", (60, 162, 240), "Sucre candi bleu"),
    ("sucrerie_violet", "candy", (160, 92, 220), "Sucre candi violet"),
    ("sucrerie_chocolat", "candy", (86, 48, 30), "Chocolat noir"),
    ("sucrerie_lait", "candy", (150, 92, 52), "Chocolat au lait"),
    ("sucrerie_biscuit", "candy", (226, 166, 88), "Gaufrette"),
    ("gelee_rouge", "gelee", (232, 40, 66), "Gélatine à la fraise"),
    ("gelee_verte", "gelee", (70, 206, 84), "Gélatine à la pomme"),
    ("gelee_jaune", "gelee", (252, 204, 40), "Gélatine au citron"),
    ("gelee_orange", "gelee", (255, 130, 30), "Gélatine à l'orange"),
]


def entries():
    """La forme attendue par details.py (blocs sans lumiere)."""
    return [{"name": name, "kind": kind, "light": 0, "fr": fr} for name, kind, _, fr in BLOCKS]


def _texture(name, kind, colour):
    """Une matiere lisse et brillante : des variations qui se raccordent d'un bloc a l'autre, sans bord visible."""
    rng = random.Random(name)
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            wave = math.sin((x + y) / 16 * math.tau) * 0.035 + math.sin((x - 2 * y) / 16 * math.tau) * 0.02
            k = 1 + wave + (rng.random() - 0.5) * 0.04
            alpha = 255
            if kind == "gelee":
                alpha = 188 + int(20 * math.sin((2 * x + y) / 16 * math.tau))
            if name == "sucrerie_biscuit" and ((x + y) % 8 == 0 or (x - y) % 8 == 0):
                k *= 0.8
            rgb = tuple(max(0, min(255, int(c * k))) for c in colour)
            img.putpixel((x, y), rgb + (alpha,))
    if name != "sucrerie_biscuit":
        # quelques reflets
        for _ in range(3):
            x, y = rng.randrange(1, 15), rng.randrange(1, 15)
            for dx, dy, amount in ((0, 0, 0.7), (1, 0, 0.35), (0, 1, 0.35)):
                r, g, b, a = img.getpixel((x + dx, y + dy))
                img.putpixel((x + dx, y + dy), tuple(int(c + (255 - c) * amount) for c in (r, g, b)) + (a,))
    return img


def textures(save):
    for name, kind, colour, _ in BLOCKS:
        save(_texture(name, kind, colour), f"block/{name}")
