#!/usr/bin/env python3
"""Genere les textures et les fichiers JSON du mod (a relancer apres modification)."""
import json
import math
import random
from pathlib import Path

from PIL import Image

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
    "itemGroup.onepiecemod": ("Mod One Piece", "One Piece Mod"),
    "onepiecemod.fruit.tooltip": ("Fruit de la Fragmentation (Paramecia)", "Chop-Chop Fruit (Paramecia)"),
    "onepiecemod.fruit.eaten": ("Vous avez mangé le Bara Bara no Mi ! Vous ne savez plus nager.", "You ate the Bara Bara no Mi! You can no longer swim."),
    "onepiecemod.fruit.already": ("Vous avez déjà ce pouvoir.", "You already have this power."),
    "onepiecemod.fruit.given": ("Pouvoir du Bara Bara no Mi donné.", "Bara Bara no Mi power granted."),
    "onepiecemod.fruit.removed": ("Pouvoir retiré.", "Power removed."),
    "onepiecemod.disabled": ("L'eau ou le granit marin bloque vos pouvoirs !", "Water or seastone blocks your powers!"),
    "onepiecemod.hud.help": ("[%s] attaquer  [%s] choisir", "[%s] use  [%s] choose"),
    "onepiecemod.menu.title": ("Techniques du Bara Bara no Mi", "Bara Bara no Mi techniques"),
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
}


def main():
    fruit_texture()
    kairoseki_texture()
    for index, name in enumerate(("fr_fr", "en_us")):
        write(ASSETS / f"lang/{name}.json", {key: value[index] for key, value in LANG.items()})
    write(ASSETS / "models/item/bara_bara_fruit.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/bara_bara_fruit"}})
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
