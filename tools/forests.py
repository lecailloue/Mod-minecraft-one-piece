"""Les forets reprises du mod Terre du Milieu : elfique, cypres et Bois-Noir."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"
ASSETS = ROOT / "assets/onepiecemod"
DATA = ROOT / "data"
SOURCE = Path(__file__).resolve().parent / "lotr"
NS = "onepiecemod"

# (nom, sorte, nom francais, nom anglais)
BLOCKS = [
    ("autumn_orange_leaves", "leaves", "Feuillage orangé", "Orange leaves"),
    ("autumn_red_leaves", "leaves", "Feuillage rouge", "Red leaves"),
    ("redwood_log", "log", "Tronc de séquoia", "Redwood log"),
    ("redwood_leaves", "leaves", "Feuillage de séquoia", "Redwood leaves"),
    ("golden_leaf_litter", "litter", "Feuilles mortes dorées", "Golden leaf litter"),
    ("orange_leaf_litter", "litter", "Feuilles mortes orange", "Orange leaf litter"),
    ("red_leaf_litter", "litter", "Feuilles mortes rouges", "Red leaf litter"),
    ("deep_leaf_litter", "litter", "Tapis de feuilles", "Deep leaf litter"),
    ("brown_leaf_litter", "litter", "Feuilles mortes brunes", "Brown leaf litter"),
    ("needle_litter", "litter", "Tapis d'aiguilles", "Needle litter"),
    ("twigs", "litter", "Brindilles", "Twigs"),
    ("pebbles", "litter", "Petits cailloux", "Pebbles"),
    ("gold_bell", "flower", "Clochette d'or", "Gold bell"),
    ("ember_bloom", "flower", "Fleur de braise", "Ember bloom"),
    ("scarlet_spike", "flower", "Épi écarlate", "Scarlet spike"),
    ("pale_daisy", "flower", "Marguerite pâle", "Pale daisy"),
    ("red_sprig", "flower", "Brin rouge", "Red sprig"),
    ("golden_lily", "flower", "Lys doré", "Golden lily"),
    ("sunstar", "flower", "Étoile du soleil", "Sunstar"),
    ("moonbell", "flower", "Clochette de lune", "Moonbell"),
    ("forest_gold", "flower", "Or des bois", "Forest gold"),
    ("snow_bell", "flower", "Perce-neige", "Snow bell"),
    ("crimson_spire", "flower", "Flèche cramoisie", "Crimson spire"),
    ("gold_tuft", "tuft", "Herbe dorée", "Gold tuft"),
    ("red_tuft", "tuft", "Herbe rouge", "Red tuft"),
    ("orange_tuft", "tuft", "Herbe orange", "Orange tuft"),
    ("green_tuft", "tuft", "Herbe des cyprès", "Green tuft"),
    ("pale_green_tuft", "tuft", "Herbe pâle", "Pale green tuft"),
    ("gold_bush", "tuft", "Buisson doré", "Gold bush"),
    ("red_bush", "tuft", "Buisson rouge", "Red bush"),
    ("fern_bush", "tuft", "Buisson de fougères", "Fern bush"),
    ("blueberry_bush", "tuft", "Myrtillier", "Blueberry bush"),
    ("amber_mushroom", "tuft", "Champignon ambré", "Amber mushroom"),
    ("pale_mushroom", "tuft", "Champignon pâle", "Pale mushroom"),
]


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False) + "\n")


def texture(source, target):
    path = ASSETS / f"textures/block/{target}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE / f"{source}.png", path)


def block(name, kind):
    ref = f"{NS}:block/{name}"
    if kind == "log":
        texture(name, name)
        texture(f"{name}_top", f"{name}_top")
        write(ASSETS / f"models/block/{name}.json", {"parent": "minecraft:block/cube_column",
                                                     "textures": {"end": f"{ref}_top", "side": ref}})
        write(ASSETS / f"blockstates/{name}.json", {"variants": {
            "axis=y": {"model": ref}, "axis=z": {"model": ref, "x": 90}, "axis=x": {"model": ref, "x": 90, "y": 90}}})
    else:
        texture(name, name)
        parent, key, layer = {"leaves": ("leaves", "all", "cutout_mipped"), "litter": ("carpet", "wool", "cutout"),
                              "flower": ("cross", "cross", "cutout"), "tuft": ("cross", "cross", "cutout")}[kind]
        write(ASSETS / f"models/block/{name}.json", {"parent": f"minecraft:block/{parent}",
                                                     "render_type": f"minecraft:{layer}", "textures": {key: ref}})
        write(ASSETS / f"blockstates/{name}.json", {"variants": {"": {"model": ref}}})
    flat = kind in ("flower", "tuft", "litter")
    write(ASSETS / f"models/item/{name}.json",
          {"parent": "minecraft:item/generated", "textures": {"layer0": ref}} if flat else {"parent": ref})
    drop = {"type": "minecraft:item", "name": f"{NS}:{name}"}
    shears = [{"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}}]
    write(DATA / NS / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [
        {"rolls": 1, "entries": [drop], "conditions": shears if kind == "leaves" else [{"condition": "minecraft:survives_explosion"}]}]})
    if kind == "log":
        write(DATA / NS / f"recipe/{name}_planks.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                                         "ingredients": [{"item": f"{NS}:{name}"}],
                                                         "result": {"id": "minecraft:spruce_planks", "count": 4}})


def generate():
    for name, kind, _, _ in BLOCKS:
        block(name, kind)
    write(ROOT / "onepiece_forests.json", [{"name": name, "kind": kind} for name, kind, _, _ in BLOCKS])


def names(kind):
    return [f"{NS}:{name}" for name, sort, _, _ in BLOCKS if sort == kind]


def lang():
    return {f"block.{NS}.{name}": (fr, en) for name, _, fr, en in BLOCKS}
