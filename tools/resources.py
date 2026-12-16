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
    "item.onepiecemod.mochi_mochi_fruit": ("Mochi Mochi no Mi", "Mochi Mochi no Mi"),
    "block.onepiecemod.mochi_block": ("Mochi", "Mochi"),
    "block.onepiecemod.mochi_haki_block": ("Mochi durci", "Hardened Mochi"),
    "entity.onepiecemod.mochi": ("Mochi", "Mochi"),
    "onepiecemod.fruit.tooltip.bara": ("Fruit de la Fragmentation (Paramecia)", "Chop-Chop Fruit (Paramecia)"),
    "onepiecemod.fruit.tooltip.mochi": ("Fruit de Katakuri (Paramecia spécial)", "Katakuri's fruit (special Paramecia)"),
    "onepiecemod.fruit.eaten.bara": ("Vous avez mangé le Bara Bara no Mi ! Vous ne savez plus nager.", "You ate the Bara Bara no Mi! You can no longer swim."),
    "onepiecemod.fruit.eaten.mochi": ("Vous avez mangé le Mochi Mochi no Mi ! Vous ne savez plus nager.", "You ate the Mochi Mochi no Mi! You can no longer swim."),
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
}


def main():
    fruit_texture()
    kairoseki_texture()
    mochi_textures()
    for index, name in enumerate(("fr_fr", "en_us")):
        write(ASSETS / f"lang/{name}.json", {key: value[index] for key, value in LANG.items()})
    write(ASSETS / "models/item/bara_bara_fruit.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/bara_bara_fruit"}})
    write(ASSETS / "models/item/mochi_mochi_fruit.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/mochi_mochi_fruit"}})
    for block in ("mochi_block", "mochi_haki_block"):
        write(ASSETS / f"models/block/{block}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{block}"}})
        write(ASSETS / f"blockstates/{block}.json", {"variants": {"": {"model": f"{NS}:block/{block}"}}})
    write(DATA / NS / "recipe/mochi_mochi_fruit.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": ["SBS", "BGB", "SBS"],
        "key": {"S": {"item": "minecraft:sugar"}, "B": {"item": "minecraft:slime_ball"}, "G": {"item": "minecraft:golden_apple"}},
        "result": {"id": f"{NS}:mochi_mochi_fruit", "count": 1}})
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
