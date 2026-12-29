#!/usr/bin/env python3
"""Le monde de Grand Line : la table des 23 iles, et tout ce qui en decoule
(blocs, textures, biomes, plantes, dimension). Appele par resources.py."""

import details
import forests
import json
import math
import random
import re
import sea
import sweets
import time
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"
NS = "onepiecemod"
ASSETS = ROOT / "assets" / NS
DATA = ROOT / "data"


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save(img, name):
    path = ASSETS / f"textures/{name}.png"
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


# --------------------------------------------------------------------------- les iles

# (espece, poids d'apparition, taille du groupe)
FARM = [("sheep", 12, 4), ("pig", 10, 4), ("chicken", 10, 4), ("cow", 8, 4)]


def isle(id, key, fr, en, relief, soil, log, leaves, flower, trees, creatures, **extra):
    base = dict(id=id, key=key, fr=fr, en=en, relief=relief, soil=soil, log=log, leaves=leaves, flower=flower,
                trees=trees, creatures=creatures, under="dirt", shore="sand", beach=66, sound="grass",
                temp=0.8, rain=0.6, sky=0x78A7FF, fog=0xC0D8FF, water=0x3F9FE4, water_fog=0x0A3060,
                grass=0x7CBD4F, foliage=0x5CA830, particle=None, plants=[], monsters=[], radius=400,
                planks="oak_planks", names=None, flower_light=0, leaf_light=0, leaf_style="feuilles", colours=[],
                forest=None, copies={})
    base.update(extra)
    return base


ISLANDS = [
    isle("0", "aube", "Île de l'Aube", "Dawn Island", "collines",
         soil=((112, 190, 72), (150, 212, 84)), log=((122, 88, 52), (96, 68, 40), (186, 148, 96)),
         leaves=((86, 160, 52), (126, 190, 62), (176, 214, 78)), flower=("fleur", (232, 60, 44), (255, 214, 60)),
         trees=[("rond", 1), ("large", "rare:3")], creatures=FARM + [("horse", 6, 4)], radius=800,  # le relief et les villes : tools/ile0/ile.py
         plants=["patch_grass_plain", "flower_default", "patch_tall_grass_2", "patch_sugar_cane", "citrouilles"],
         names=("Herbe d'aube", "Tronc d'aubier", "Feuillage d'aube", "Coquelicot d'aube")),
    isle("1.1", "cerisiers", "Elyshimasi", "Elyshimasi", "collines",  # dessinee par tools/ile11 : rayon 800, six biomes ; ne pas relancer sans les garder
         soil=((132, 190, 100), (226, 170, 190)), log=((88, 52, 56), (64, 38, 42), (206, 150, 140)),
         leaves=((244, 150, 190), (255, 184, 212), (255, 222, 234)), flower=("tulipe", (255, 120, 170), (255, 240, 244)),
         trees=[("sakura", 1)], creatures=[("pig", 8, 3), ("rabbit", 12, 3), ("sheep", 8, 4), ("chicken", 8, 4)],
         particle="cherry_leaves", sky=0x8FB8FF, fog=0xF6D6E8, grass=0x8FCB6A, planks="cherry_planks",
         plants=["patch_grass_plain", "flower_meadow", "patch_sugar_cane"],
         names=("Herbe aux pétales", "Tronc de cerisier sacré", "Fleurs de cerisier", "Tulipe rose")),
    isle("1.2", "elfique", "Île Elfique", "Elven Island", "canyons",
         soil=((132, 164, 76), (178, 158, 70)), log=((150, 116, 70), (120, 90, 56), (210, 180, 120)),
         leaves=((214, 168, 46), (232, 190, 60), (248, 214, 90)), flower=("etoile", (255, 120, 30), (240, 60, 40)),
         trees=[], forest="elfique", creatures=[("fox", 8, 2), ("rabbit", 8, 3), ("sheep", 6, 3), ("pig", 6, 3), ("chicken", 8, 3)],
         temp=0.6, rain=0.7, sky=8828144, fog=15326644, water=4165584, water_fog=933212, grass=9285205, foliage=12623936,
         particle="spore_blossom_air@0.0035", planks="birch_planks", plants=["patch_large_fern", "brown_mushroom_normal"],
         copies={"log": "golden_log", "log_top": "golden_log_top", "leaves": "golden_leaves", "flower": "flame_rose"},
         names=("Herbe elfique", "Tronc doré", "Feuillage doré", "Rose de flamme")),
    isle("1.3", "champignons", "Île aux Champignons", "Mushroom Island", "collines",
         soil=((128, 96, 150), (168, 132, 178)), log=((222, 212, 190), (196, 184, 160), (236, 228, 210)),
         leaves=((196, 40, 52), (220, 58, 60), (250, 236, 220)), flower=("champi", (100, 230, 220), (230, 255, 250)),
         trees=[("champignon", 1)], creatures=[("mooshroom", 20, 4), ("rabbit", 6, 3)], leaf_style="chapeau",
         particle="spore_blossom_air", sky=0x8C86D8, fog=0xC9B8E6, grass=0x9A78B0, flower_light=10, sound="grass",
         plants=["brown_mushroom_normal", "red_mushroom_normal", "patch_grass_plain"],
         names=("Mycélium violet", "Pied de champignon géant", "Chapeau de champignon géant", "Champilune")),
    isle("2.1", "desert", "Île des Sables", "Sand Island", "dunes",
         soil=((230, 204, 140), (240, 218, 160)), log=((150, 112, 66), (122, 90, 52), (196, 158, 100)),
         leaves=((68, 138, 44), (102, 166, 50), (150, 190, 70)), flower=("fleur", (240, 70, 130), (255, 220, 90)),
         trees=[("palmier", "rare:5")], creatures=[("camel", 14, 2), ("rabbit", 16, 3)], sound="sand",
         under="sandstone", temp=2.0, rain=0.0, sky=0x6FB4FF, fog=0xF0DCA8, grass=0xBFB755, planks="birch_planks",
         plants=["patch_dead_bush_2", "patch_cactus_desert", "patch_sugar_cane_desert"],
         names=("Sable doré", "Tronc de palmier des sables", "Palmes des sables", "Rose du désert")),
    isle("2.2", "neige", "Île des Neiges", "Snow Island", "montagne",
         soil=((240, 248, 255), (218, 232, 250)), log=((84, 66, 60), (62, 48, 46), (150, 120, 100)),
         leaves=((46, 92, 86), (76, 128, 120), (220, 240, 248)), flower=("cristal", (130, 200, 255), (240, 252, 255)),
         trees=[("pin", 2)], creatures=[("polar_bear", 6, 2), ("fox", 10, 3), ("rabbit", 12, 3), ("sheep", 6, 3)],
         sound="snow", temp=-0.5, rain=0.8, sky=0x8FB0D8, fog=0xDCE8F4, water=0x3D6FD6, grass=0x80B497,
         particle="snowflake", planks="spruce_planks", flower_light=7, plants=[],
         names=("Neige éternelle", "Tronc de sapin givré", "Aiguilles givrées", "Fleur de givre")),
    isle("2.3", "automne", "Île d'Automne", "Autumn Island", "collines",
         soil=((176, 134, 56), (198, 108, 40)), log=((96, 58, 36), (72, 42, 28), (178, 122, 78)),
         leaves=((196, 70, 24), (232, 122, 28), (246, 178, 40)), flower=("etoile", (200, 60, 30), (250, 180, 40)),
         trees=[("large", 1), ("rond", 1)], creatures=[("fox", 10, 3), ("wolf", 6, 4), ("pig", 8, 4), ("sheep", 8, 4)],
         sky=0x88AEE0, fog=0xF0D2A8, grass=0xC0903C, foliage=0xD06820, particle="dust:0.93,0.48,0.12",
         planks="acacia_planks", plants=["patch_grass_plain", "citrouilles", "baies", "brown_mushroom_normal", "patch_large_fern"],
         names=("Herbe rousse", "Tronc d'érable", "Feuilles d'érable", "Chrysanthème")),
    isle("3.1", "volcan", "Île du Volcan", "Volcano Island", "volcan",
         soil=((64, 56, 58), (92, 74, 70)), log=((40, 32, 32), (24, 18, 18), (120, 60, 40)),
         leaves=((140, 36, 16), (220, 82, 18), (255, 170, 40)), flower=("touffe", (255, 110, 20), (255, 220, 80)),
         trees=[("mort", 1), ("parasol", "rare:2")], creatures=[("goat", 8, 3), ("rabbit", 6, 2)], under="stone", shore="black",
         temp=2.0, rain=0.0, sky=0x9A8A90, fog=0x8A6A60, grass=0x6A5A40, water=0x4A6A8A, particle="ash",
         planks="dark_oak_planks", flower_light=9, leaf_light=7, plants=["patch_dead_bush_2"],
         names=("Cendre volcanique", "Tronc calciné", "Feuilles de braise", "Herbe de feu")),
    isle("3.2", "cristal", "Île de Cristal", "Crystal Island", "aiguilles",
         soil=((150, 170, 220), (196, 180, 236)), log=((120, 110, 170), (92, 84, 140), (200, 190, 240)),
         leaves=((110, 220, 236), (170, 240, 250), (240, 255, 255)), flower=("cristal", (210, 120, 255), (250, 230, 255)),
         trees=[("cristal", 2), ("rond", "rare:3")], creatures=[("rabbit", 10, 3), ("sheep", 8, 4)], leaf_style="cristal",
         under="stone", sky=0x9AA0FF, fog=0xD8D0FF, water=0x66C8F0, grass=0x9FC8D8, particle="end_rod",
         flower_light=12, leaf_light=9, plants=["amethystes"],
         names=("Roche de cristal", "Cœur de cristal", "Cristal lumineux", "Éclat violet")),
    isle("3.3", "cypres", "Île aux Cyprès", "Cypress Island", "collines",
         soil=((78, 140, 58), (104, 108, 58)), log=((104, 74, 56), (80, 56, 42), (170, 130, 90)),
         leaves=((36, 92, 60), (50, 110, 70), (70, 130, 80)), flower=("tulipe", (220, 40, 40), (250, 120, 60)),
         trees=[], forest="cypres", creatures=[("fox", 9, 2), ("rabbit", 6, 3), ("pig", 10, 3), ("frog", 6, 3), ("chicken", 6, 3)],
         temp=0.55, rain=0.85, sky=8366296, fog=13031134, water=4160396, water_fog=1981254, grass=5147706, foliage=3104298,
         particle="spore_blossom_air@0.002", planks="spruce_planks", plants=["patch_large_fern", "brown_mushroom_normal"],
         copies={"log": "cypress_log", "log_top": "cypress_log_top", "leaves": "cypress_leaves", "flower": "forest_poppy"},
         names=("Herbe des cyprès", "Tronc de cyprès", "Feuillage de cyprès", "Coquelicot des bois")),
    isle("4", "marineford", "Marineford", "Marineford", "marineford",
         soil=((196, 200, 208), (214, 216, 222)), log=((150, 140, 126), (122, 114, 102), (214, 200, 170)),
         leaves=((38, 96, 120), (58, 124, 140), (90, 156, 160)), flower=("tulipe", (60, 120, 230), (240, 248, 255)),
         trees=[("pin", "rare:4")], creatures=[("horse", 8, 3), ("sheep", 6, 3), ("chicken", 6, 4)], radius=600,
         under="stone", shore="gravel", sound="stone", sky=0x70A8F8, fog=0xC8DCF8, grass=0x80B070, planks="spruce_planks",
         plants=["patch_grass_plain", "flower_default"],
         names=("Pavé de la Marine", "Tronc de pin marin", "Aiguilles de pin marin", "Fleur de la Marine")),
    isle("5.1", "bonbons", "Île Bonbon", "Candy Island", "collines",
         soil=((250, 160, 196), (255, 196, 218)), log=((244, 238, 226), (230, 90, 110), (250, 240, 230)),
         leaves=((255, 120, 170), (255, 250, 250), (130, 220, 240)), flower=("bulbe", (255, 90, 120), (255, 240, 120)),
         trees=[], colours=[("fraise", (240, 60, 110), "sucette"), ("menthe", (60, 210, 190), "sucette"),
                             ("citron", (255, 210, 50), "sucette"), ("myrtille", (110, 100, 240), "sucette")], creatures=[("pig", 14, 4), ("rabbit", 12, 3), ("chicken", 8, 4)], leaf_style="bonbon",
         under="dirt", sky=0x9FD0FF, fog=0xFFE0F0, water=0x60D8F0, grass=0xF0A0D0, particle="happy_villager",
         planks="cherry_planks", plants=["patch_grass_plain", "citrouilles", "patch_sugar_cane", "melons"],
         names=("Glaçage à la fraise", "Sucre d'orge", "Bonbon géant", "Sucette fleurie")),
    isle("5.2", "lions", "Île des Lions", "Lion Island", "plaine",
         soil=((208, 178, 80), (184, 168, 66)), log=((126, 106, 86), (102, 84, 68), (180, 120, 70)),
         leaves=((110, 130, 30), (140, 150, 36), (176, 170, 50)), flower=("touffe", (236, 190, 60), (250, 226, 130)),
         trees=[("parasol", "rare:3")], creatures=[("horse", 10, 4), ("llama", 8, 4), ("donkey", 6, 2), ("armadillo", 10, 2), ("cow", 8, 4)],
         temp=2.0, rain=0.0, sky=0x78B0FF, fog=0xE8D8A8, grass=0xC8B046, foliage=0xAEA42A, planks="acacia_planks",
         plants=["patch_grass_savanna", "patch_tall_grass_2", "patch_dead_bush_2", "citrouilles"],
         names=("Herbe dorée", "Tronc parasol", "Ombrelle de la savane", "Crinière d'or")),
    isle("6.1", "sombre", "Forêt Sombre", "Dark Forest", "collines",
         soil=((58, 80, 40), (74, 60, 40)), log=((62, 44, 26), (44, 30, 18), (104, 76, 46)),
         leaves=((40, 74, 30), (52, 88, 36), (66, 104, 44)), flower=("bulbe", (150, 90, 200), (210, 170, 240)),
         trees=[], forest="sombre", creatures=[("rabbit", 4, 2)], temp=0.5, rain=0.8,
         sky=4872816, fog=2765368, water=3033672, water_fog=528912, grass=4152370, foliage=3428394,
         planks="dark_oak_planks", monsters=[("spider", 120, 2), ("witch", 15, 1)],
         plants=["patch_large_fern", "brown_mushroom_normal", "red_mushroom_normal", "champignons_geants"],
         names=("Terreau sombre", "Tronc du Bois-Noir", "Feuillage sombre", "Fleur du Bois-Noir")),
    isle("6.2", "geants", "Île des Géants", "Giant Island", "plaine",
         soil=((90, 150, 66), (120, 140, 60)), log=((130, 72, 48), (100, 52, 36), (190, 128, 84)),
         leaves=((38, 100, 46), (58, 128, 52), (94, 154, 60)), flower=("etoile", (250, 240, 120), (240, 140, 30)),
         trees=[("geant", "rare:3"), ("rond", "rare:3")], creatures=FARM + [("wolf", 5, 3)], grass=0x58A044,
         planks="jungle_planks", plants=["patch_large_fern", "patch_grass_jungle", "baies", "brown_mushroom_normal"],
         names=("Humus des géants", "Tronc de séquoia", "Feuillage de séquoia", "Soleil des géants")),
    isle("7.1", "corail", "Île Corail", "Coral Island", "atoll",
         soil=((244, 226, 190), (250, 206, 176)), log=((168, 128, 80), (138, 102, 62), (210, 170, 110)),
         leaves=((30, 150, 80), (60, 180, 90), (140, 210, 90)), flower=("etoile", (255, 100, 90), (255, 230, 170)),
         trees=[("palmier", 1), ("corail", "rare:3")], creatures=[("turtle", 14, 4), ("parrot", 10, 2), ("chicken", 8, 4)],
         sound="sand", under="sandstone", temp=1.4, rain=0.4, sky=0x66C4FF, fog=0xBCECF8, water=0x22D8E0,
         water_fog=0x087888, grass=0x8CD060, beach=64, planks="birch_planks",
         plants=["patch_sugar_cane", "melons", "patch_grass_jungle"],
         names=("Sable de corail", "Tronc de cocotier", "Palmes du lagon", "Étoile corail")),
    isle("7.2", "bambous", "Île Bambou", "Bamboo Island", "terrasses",
         soil=((138, 170, 80), (160, 184, 96)), log=((130, 170, 60), (100, 140, 44), (196, 210, 120)),
         leaves=((90, 160, 50), (130, 190, 60), (190, 220, 90)), flower=("fleur", (250, 250, 250), (250, 210, 80)),
         trees=[("bambou", 2), ("sakura", "rare:8")], creatures=[("panda", 24, 2), ("chicken", 8, 4), ("pig", 6, 3)],
         temp=0.95, rain=0.9, sky=0x84B4F0, fog=0xD4ECD0, grass=0x8CC850, planks="bamboo_planks",
         plants=["bamboo_light", "patch_grass_jungle", "patch_large_fern", "patch_sugar_cane", "patch_waterlily"],
         names=("Herbe de jade", "Grand bambou", "Feuilles de bambou", "Orchidée blanche")),
    isle("8", "marie_joie", "Marie Joie", "Mary Geoise", "plateau",
         soil=((236, 232, 222), (246, 242, 232)), log=((226, 220, 208), (202, 194, 180), (240, 232, 214)),
         leaves=((222, 170, 40), (246, 204, 62), (255, 236, 132)), flower=("tulipe", (255, 214, 60), (255, 250, 220)),
         trees=[("rond", 1), ("large", "rare:3")], creatures=[("horse", 10, 3), ("sheep", 10, 4), ("rabbit", 6, 3)], radius=600,
         under="calcite", shore="gravel", sound="stone", sky=0x84BCFF, fog=0xF4ECD8, grass=0xA8D070, particle="wax_on",
         planks="birch_planks", leaf_light=6, plants=["patch_grass_plain", "flower_meadow", "flower_default"],
         names=("Marbre céleste", "Tronc de marbre", "Feuillage d'or", "Tulipe impériale")),
    isle("9.1", "foudre", "Île de la Foudre", "Thunder Island", "canyons",
         soil=((70, 76, 104), (92, 98, 128)), log=((56, 56, 84), (38, 38, 62), (130, 130, 180)),
         leaves=((60, 130, 250), (130, 200, 255), (240, 250, 255)), flower=("cristal", (255, 236, 70), (255, 255, 220)),
         trees=[("foudre", 1)], creatures=[("goat", 8, 3), ("rabbit", 4, 2)], under="stone", shore="gravel",
         temp=0.4, rain=0.9, sky=0x44507C, fog=0x60688C, water=0x304898, grass=0x6870A0, particle="electric_spark",
         flower_light=11, leaf_light=13, planks="dark_oak_planks", monsters=[("creeper", 120, 3)], plants=["patch_dead_bush_2"],
         names=("Roche foudroyée", "Tronc d'orage", "Arcs électriques", "Éclair-fleur")),
    isle("9.2", "lucioles", "Île Luminescente", "Glowing Island", "collines",
         soil=((30, 90, 104), (44, 112, 118)), log=((40, 54, 90), (26, 36, 66), (90, 130, 180)),
         leaves=((40, 180, 220), (90, 240, 220), (190, 120, 255)), flower=("bulbe", (140, 255, 230), (240, 255, 250)),
         trees=[("saule", "rare:2"), ("champignon", "rare:3"), ("large", "rare:3")], creatures=[("rabbit", 10, 3), ("sheep", 6, 4), ("frog", 6, 3)],
         sky=0x262A5C, fog=0x1E3A58, water=0x1CC0D0, water_fog=0x06303C, grass=0x2C9C90, foliage=0x2C9C90,
         particle="glow", flower_light=14, leaf_light=13, planks="warped_planks",
         plants=["patch_grass_plain", "patch_large_fern", "patch_waterlily"],
         names=("Mousse luminescente", "Tronc bleu nuit", "Feuillage lumineux", "Lanterne des lucioles")),
    isle("9.3", "prehistoire", "Île Préhistorique", "Prehistoric Island", "montagne",
         soil=((124, 130, 60), (146, 120, 58)), log=((110, 86, 52), (84, 64, 40), (170, 140, 90)),
         leaves=((60, 126, 40), (96, 150, 36), (150, 170, 50)), flower=("touffe", (170, 70, 160), (230, 140, 210)),
         trees=[("fougere", 1), ("geant", "rare:5")], creatures=[("armadillo", 14, 3), ("chicken", 10, 4), ("turtle", 6, 3), ("horse", 6, 3)],
         temp=1.0, rain=0.8, sky=0x90B8E8, fog=0xD0D8B8, grass=0x90A838, planks="jungle_planks",
         plants=["patch_large_fern", "patch_tall_grass_2", "patch_grass_jungle", "patch_sugar_cane", "melons", "os"],
         names=("Terre ancienne", "Tronc préhistorique", "Fronde géante", "Plante des origines")),
    isle("9.4", "arc_en_ciel", "Île Arc-en-ciel", "Rainbow Island", "terrasses",
         soil=((120, 200, 150), (150, 190, 230)), log=((240, 236, 244), (212, 204, 228), (248, 240, 250)),
         leaves=((255, 140, 190), (255, 170, 210), (255, 206, 230)), flower=("fleur", (190, 100, 255), (255, 240, 90)),
         trees=[("rond", "rare:2"), ("sucette", "rare:3")], creatures=[("parrot", 16, 3), ("sheep", 14, 4), ("rabbit", 8, 3)],
         colours=[("rose", (238, 122, 190), "rond"), ("turquoise", (96, 208, 226), "rond"), ("bleu", (84, 132, 232), "rond"),
                 ("orange", (246, 166, 76), "rond"), ("violet", (170, 112, 228), "rond"), ("rouge", (232, 88, 108), "rond")],
         sky=0x8CC0FF, fog=0xE8E0FF, water=0x50B8F8, grass=0x70D8A0, particle="composter",
         planks="birch_planks", leaf_light=5, plants=["patch_grass_plain", "flower_flower_forest", "flower_meadow"],
         names=("Herbe prisme", "Tronc nacré", "Feuillage arc-en-ciel", "Iris prisme")),
    isle("10", "laugh_tale", "Laugh Tale", "Laugh Tale", "laugh_tale",
         soil=((64, 190, 130), (96, 212, 140)), log=((168, 118, 60), (136, 92, 46), (230, 190, 110)),
         leaves=((60, 170, 90), (150, 214, 70), (255, 216, 70)), flower=("etoile", (255, 208, 40), (255, 255, 230)),
         trees=[("large", 1), ("palmier", "rare:2"), ("geant", "rare:7"), ("sakura", "rare:4")],
         creatures=FARM + [("parrot", 16, 3), ("horse", 6, 3), ("turtle", 6, 3), ("panda", 3, 2)], radius=600,
         temp=0.9, rain=0.6, sky=0x6CC0FF, fog=0xFFF0C8, water=0x30D0D8, grass=0x40C878, particle="wax_on",
         leaf_light=6, plants=["patch_grass_jungle", "flower_flower_forest", "melons", "patch_sugar_cane", "patch_large_fern", "citrouilles"],
         names=("Herbe de la joie", "Tronc doré", "Feuillage du rire", "Fleur de Roger")),
]

LOOK = {
    'aube': {'soil': ((92, 140, 44), (116, 164, 52)), 'log': ((110, 80, 48), (86, 62, 38), (186, 148, 96)), 'leaves': ((62, 118, 36), (86, 146, 44), (120, 172, 54)), 'sky': 8695028, 'fog': 13950196, 'grass': 7383092, 'foliage': 5541928, 'particle': None, 'plants': ['patch_sugar_cane', 'citrouilles']},
    'cerisiers': {'soil': ((110, 154, 64), (208, 146, 188)), 'log': ((84, 52, 56), (60, 36, 40), (206, 150, 140)), 'leaves': ((224, 124, 190), (244, 160, 214), (253, 204, 236)), 'relief': 'colline_pic', 'sky': 9480436, 'fog': 14996720, 'grass': 8432712, 'foliage': 6854704, 'plants': ['patch_sugar_cane']},
    'champignons': {'soil': ((118, 52, 62), (86, 88, 48)), 'log': ((182, 174, 162), (150, 142, 132), (226, 218, 204)), 'leaves': ((122, 26, 36), (164, 36, 44), (200, 56, 56)), 'sky': 9216232, 'fog': 13155552, 'grass': 7109688, 'foliage': 9056312, 'particle': 'crimson_spore', 'plants': []},
    'desert': {'soil': ((232, 212, 162), (242, 226, 182)), 'leaves': ((74, 120, 40), (104, 146, 48), (148, 172, 66)), 'relief': 'mesas', 'sky': 8434932, 'fog': 15787208, 'grass': 11840600, 'foliage': 8686648, 'particle': None, 'plants': ['patch_sugar_cane_desert']},
    'neige': {'soil': ((242, 248, 255), (222, 234, 250)), 'leaves': ((34, 68, 54), (50, 90, 70), (78, 118, 96)), 'relief': 'falaises', 'under': 'stone', 'sky': 9219812, 'fog': 14476536, 'plants': []},
    'automne': {'soil': ((158, 116, 40), (178, 96, 32)), 'leaves': ((160, 70, 18), (200, 98, 24), (226, 136, 34)), 'sky': 9219304, 'fog': 15784124, 'grass': 11043888, 'plants': ['citrouilles', 'patch_sugar_cane']},
    'volcan': {'soil': ((68, 58, 56), (96, 68, 48)), 'log': ((62, 46, 38), (44, 32, 28), (120, 70, 44)), 'leaves': ((128, 62, 16), (166, 86, 20), (198, 110, 30)), 'sky': 9215176, 'fog': 11838636, 'grass': 7101496, 'foliage': 9196568, 'particle': 'white_ash', 'leaf_light': 0, 'plants': []},
    'cristal': {'soil': ((236, 244, 255), (212, 226, 250)), 'log': ((90, 82, 96), (68, 62, 76), (170, 150, 150)), 'leaves': ((90, 128, 150), (130, 170, 190), (214, 232, 244)), 'relief': 'plaine', 'sky': 9482480, 'fog': 13950204, 'temp': -0.4, 'rain': 0.6, 'particle': 'snowflake', 'leaf_light': 0, 'plants': []},
    'lucioles': {'soil': ((38, 96, 80), (52, 124, 96)), 'log': ((108, 72, 50), (82, 54, 38), (170, 126, 84)), 'leaves': ((52, 168, 174), (80, 200, 200), (124, 228, 220)), 'sky': 7115992, 'fog': 10272992, 'water': 2928848, 'grass': 2920576, 'foliage': 3448992, 'leaf_light': 6, 'plants': ['patch_waterlily']},
    'arc_en_ciel': {'soil': ((90, 148, 66), (112, 170, 80)), 'leaves': ((232, 110, 180), (246, 146, 206), (255, 190, 230)), 'relief': 'collines', 'sky': 8957176, 'fog': 14735612, 'grass': 7121992, 'particle': None, 'leaf_light': 0, 'plants': ['patch_sugar_cane']},
    'foudre': {'soil': ((62, 100, 32), (78, 118, 38)), 'log': ((108, 72, 40), (84, 54, 30), (170, 126, 80)), 'leaves': ((34, 86, 20), (50, 110, 26), (76, 140, 36)), 'relief': 'riviere', 'under': 'stone', 'shore': 'gravel', 'temp': 0.8, 'sky': 8692960, 'fog': 12899560, 'water': 3959948, 'grass': 5277736, 'foliage': 3961888, 'particle': None, 'leaf_light': 0, 'flower_light': 8, 'plants': ['patch_waterlily']},
    'geants': {'soil': ((76, 116, 42), (96, 134, 48)), 'leaves': ((44, 92, 24), (64, 118, 32), (96, 146, 42)), 'relief': 'buttes', 'sky': 9219308, 'fog': 13687024, 'grass': 6328380, 'foliage': 4486180, 'plants': ['patch_sugar_cane']},
    'prehistoire': {'soil': ((66, 108, 32), (88, 120, 40)), 'leaves': ((38, 90, 22), (58, 118, 30), (90, 144, 40)), 'relief': 'riviere', 'sky': 8955100, 'fog': 12635352, 'water': 4222064, 'grass': 5538856, 'foliage': 3960864, 'plants': ['patch_waterlily', 'melons', 'os']},
    'corail': {'soil': ((88, 132, 46), (106, 148, 52)), 'log': ((110, 82, 52), (86, 62, 40), (176, 136, 90)), 'leaves': ((44, 100, 28), (66, 126, 34), (100, 154, 46)), 'relief': 'gorge', 'under': 'stone', 'shore': 'sand', 'sound': 'grass', 'temp': 0.8, 'rain': 0.8, 'sky': 8956132, 'fog': 13161704, 'water': 3964036, 'water_fog': 1060920, 'grass': 6066224, 'foliage': 4750372, 'planks': 'jungle_planks', 'plants': ['patch_waterlily', 'patch_sugar_cane']},
    'bambous': {'soil': ((112, 148, 50), (134, 160, 56)), 'log': ((124, 160, 52), (98, 132, 40), (196, 210, 120)), 'leaves': ((74, 136, 36), (104, 166, 44), (150, 196, 60)), 'relief': 'plaine', 'sky': 8958184, 'fog': 13690060, 'grass': 7645236, 'foliage': 5540904, 'plants': ['patch_sugar_cane', 'patch_waterlily']},
    'lions': {'soil': ((90, 144, 46), (112, 162, 54)), 'log': ((104, 78, 48), (80, 60, 36), (180, 140, 90)), 'leaves': ((56, 110, 32), (78, 134, 40), (112, 160, 52)), 'relief': 'colline_pic', 'temp': 0.8, 'rain': 0.6, 'sky': 8957172, 'fog': 14212344, 'grass': 6855732, 'foliage': 5277736, 'plants': []}}

# les iles refaites d'apres l'image : nouvel aspect, et leurs arbres viennent du decor (tools/details.py)
for island in ISLANDS:
    if island["key"] in LOOK:
        island.update(LOOK[island["key"]], trees=[])

# l'herbe des cerisiers reste verte : le rose vient des tapis de petales
for island in ISLANDS:
    if island["key"] == "cerisiers":
        island["soil"] = ((110, 154, 64), (124, 168, 72))

# des plages de sable partout (noir au volcan), et le bloc qu'on trouve sous l'herbe
for island in ISLANDS:
    island["shore"] = "black" if island["shore"] == "black" else "sand"
    island["beach"] = 64 if island["key"] in ("foudre", "prehistoire", "corail") else 65
    if island["key"] == "volcan":
        island["under"] = "tuff"
    island["plants"] = [name for name in island["plants"] if name != "patch_waterlily"]

# la route monte vers le nord : etape -> iles cote a cote
SPACING = 6500
for island in ISLANDS:
    stage = int(island["id"].split(".")[0])
    row = [other for other in ISLANDS if int(other["id"].split(".")[0]) == stage]
    island["x"] = int((row.index(island) - (len(row) - 1) / 2) * SPACING)
    island["z"] = -stage * SPACING

# --------------------------------------------------------------------------- textures

DIRT = (134, 96, 67)


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def grain(rng, colour, amount):
    g = rng.randrange(-amount, amount + 1)
    return tuple(max(0, min(255, c + g)) for c in colour[:3])


def noisy(rng, first, second, amount=12, size=16):
    img = Image.new("RGBA", (size, size))
    for y in range(size):
        for x in range(size):
            base = first if rng.random() < 0.55 else second
            img.putpixel((x, y), grain(rng, base, amount) + (255,))
    return img


def soil_textures(island, rng):
    key = island["key"]
    first, second = island["soil"]
    top = details.ground(rng, [first, second])
    if key == "marineford" or key == "marie_joie":
        # des dalles avec des joints discrets
        line = mix(first, (110, 112, 124), 0.22)
        for i in range(16):
            for p in ((i, 0), (i, 8), (0 if i < 8 else 8, i)):
                top.putpixel(p, grain(rng, line, 4) + (255,))
    elif key in ("cristal", "foudre", "lucioles", "arc_en_ciel", "laugh_tale"):
        for _ in range(3):
            bright = {"foudre": (255, 240, 120), "lucioles": (150, 255, 230), "laugh_tale": (255, 224, 90)}.get(key, (250, 250, 255))
            top.putpixel((rng.randrange(16), rng.randrange(16)), bright + (255,))
    save(top, f"block/{key}_soil_top")
    save(details.fringe(rng, top), f"block/{key}_soil_overlay")


def log_textures(island, rng):
    key = island["key"]
    bark, dark, wood = island["log"]
    side = Image.new("RGBA", (16, 16))
    columns = [dark if rng.random() < 0.34 else bark for _ in range(16)]
    for y in range(16):
        for x in range(16):
            colour = columns[x] if rng.random() < 0.86 else (dark if columns[x] == bark else bark)
            if key == "bonbons":
                colour = dark if (x + y) % 8 < 3 else bark
            elif key == "bambous":
                colour = dark if y in (0, 8) else (mix(bark, (255, 255, 200), 0.25) if y in (1, 9) else bark)
            side.putpixel((x, y), grain(rng, colour, 8) + (255,))
    save(side, f"block/{key}_log")
    end = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            ring = max(abs(x - 7.5), abs(y - 7.5))
            colour = dark if ring > 7 else (mix(wood, dark, 0.35) if int(ring) % 3 == 1 else wood)
            end.putpixel((x, y), grain(rng, colour, 6) + (255,))
    save(end, f"block/{key}_log_top")


def leaf_textures(island, rng):
    key, style = island["key"], island["leaf_style"]
    a, b, c = island["leaves"]
    img = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            roll = rng.random()
            colour = a if roll < 0.45 else (b if roll < 0.82 else c)
            alpha = 255
            if style == "feuilles":
                alpha = 0 if rng.random() < 0.2 else 255
            elif style == "chapeau":
                spot = ((x - 4) ** 2 + (y - 4) ** 2 < 6) or ((x - 12) ** 2 + (y - 10) ** 2 < 9) or ((x - 3) ** 2 + (y - 13) ** 2 < 3)
                colour = c if spot else (a if roll < 0.5 else b)
            elif style == "cristal":
                facet = ((x + y) // 5 + (x - y) // 6) % 3
                colour = (a, b, c)[facet]
                if x % 7 == 0 and roll < 0.5:
                    colour = c
            elif style == "bonbon":
                angle = math.atan2(y - 7.5, x - 7.5)
                turn = (math.hypot(x - 7.5, y - 7.5) / 3 + angle / math.tau * 3) % 3
                colour = (a, b, c)[int(turn) % 3]
            elif style == "arc":
                rainbow = [(245, 80, 90), (250, 150, 50), (250, 220, 70), (90, 210, 110), (70, 160, 250), (170, 100, 240)]
                colour = rainbow[((x + y) // 3) % 6]
                alpha = 0 if rng.random() < 0.12 else 255
            img.putpixel((x, y), grain(rng, colour, 10) + (alpha,))
    save(img, f"block/{key}_leaves")


def rich_textures(island, rng):
    """Le feuillage des iles refaites : des feuilles qui se chevauchent."""
    key = island["key"]
    style = {"cerisiers": "petale", "arc_en_ciel": "petale", "neige": "aiguille", "cristal": "aiguille", "desert": "palme",
             "bambous": "palme"}.get(key, "feuille")
    save(details.leaf_texture(rng, island["leaves"], style), f"block/{key}_leaves")


def flower_texture(island, rng):
    key = island["key"]
    style, petal, centre = island["flower"]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    stem = (60, 130, 50)

    def dot(x, y, colour):
        if 0 <= x < 16 and 0 <= y < 16:
            img.putpixel((x, y), grain(rng, colour, 8) + (255,))

    if style == "touffe":
        for base in (3, 6, 8, 10, 13):
            height = rng.randrange(8, 14)
            x = base
            for step in range(height):
                if step % 4 == 3:
                    x += 1 if base > 7 else -1
                dot(x, 15 - step, mix(mix(petal, (60, 40, 20), 0.5), petal, step / height))
            dot(x, 15 - height, centre)
    else:
        for y in range(8, 16):
            dot(8, y, stem)
        for x, y in ((6, 12), (7, 13), (10, 11), (9, 12)):
            dot(x, y, mix(stem, (140, 200, 80), 0.4))
        if style == "fleur":
            for x in range(5, 12):
                for y in range(3, 10):
                    if (x - 8) ** 2 + (y - 6) ** 2 <= 9:
                        dot(x, y, petal)
            for x, y in ((8, 6), (7, 6), (8, 5), (8, 7), (9, 6)):
                dot(x, y, centre)
        elif style == "tulipe":
            for y, half in ((3, 0), (4, 1), (5, 2), (6, 2), (7, 2), (8, 1)):
                for x in range(8 - half - 1, 8 + half + 1):
                    dot(x, y, petal if (x + y) % 3 else mix(petal, centre, 0.5))
            for x in (5, 8, 10):
                dot(x, 3, petal)
        elif style == "etoile":
            for i in range(5):
                for r in range(1, 5):
                    angle = -math.pi / 2 + i * math.tau / 5
                    dot(int(round(8 + math.cos(angle) * r)), int(round(6 + math.sin(angle) * r)), petal)
            for x, y in ((8, 6), (7, 6), (8, 7), (7, 7)):
                dot(x, y, centre)
        elif style == "bulbe":
            for x in range(5, 12):
                for y in range(3, 10):
                    d = (x - 8) ** 2 + (y - 6) ** 2
                    if d <= 10:
                        dot(x, y, centre if d <= 2 else petal)
        elif style == "champi":
            for y in range(9, 16):
                for x in (7, 8, 9):
                    dot(x, y, (232, 224, 206))
            for y, half in ((5, 1), (6, 3), (7, 4), (8, 4)):
                for x in range(8 - half, 8 + half + 1):
                    dot(x, y, petal)
            for x, y in ((7, 6), (10, 7), (5, 8)):
                dot(x, y, centre)
        elif style == "cristal":
            for y, half in ((2, 0), (3, 0), (4, 1), (5, 1), (6, 1), (7, 2), (8, 2), (9, 1), (10, 1)):
                for x in range(8 - half, 8 + half + 1):
                    dot(x, y, centre if x == 8 - half else petal)
            for x, y in ((5, 9), (5, 8), (5, 7), (11, 10), (11, 9), (6, 10)):
                dot(x, y, petal)
    save(img, f"block/{key}_flower")


# --------------------------------------------------------------------------- blocs

def block_files(island):
    key = island["key"]
    soil, log, leaves, flower = (f"{key}_{kind}" for kind in ("soil", "log", "leaves", "flower"))
    models, items = ASSETS / "models/block", ASSETS / "models/item"
    details.soil_model(soil, island["under"])
    write(models / f"{log}.json", {"parent": "minecraft:block/cube_column",
                                   "textures": {"end": f"{NS}:block/{log}_top", "side": f"{NS}:block/{log}"}})
    write(models / f"{leaves}.json", {"parent": "minecraft:block/leaves", "render_type": "minecraft:cutout_mipped",
                                      "textures": {"all": f"{NS}:block/{leaves}"}})
    write(models / f"{flower}.json", {"parent": "minecraft:block/cross", "render_type": "minecraft:cutout",
                                      "textures": {"cross": f"{NS}:block/{flower}"}})
    for name in (leaves, flower):
        write(ASSETS / f"blockstates/{name}.json", {"variants": {"": {"model": f"{NS}:block/{name}"}}})
    write(ASSETS / f"blockstates/{log}.json", {"variants": {
        "axis=y": {"model": f"{NS}:block/{log}"},
        "axis=z": {"model": f"{NS}:block/{log}", "x": 90},
        "axis=x": {"model": f"{NS}:block/{log}", "x": 90, "y": 90}}})
    for name in (soil, log, leaves):
        write(items / f"{name}.json", {"parent": f"{NS}:block/{name}"})
    write(items / f"{flower}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:block/{flower}"}})

    survives = [{"condition": "minecraft:survives_explosion"}]
    for name in (soil, log, flower):
        write(DATA / NS / f"loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{name}"}], "conditions": survives}]})
    write(DATA / NS / f"loot_table/blocks/{leaves}.json", {"type": "minecraft:block", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:alternatives", "children": [
            {"type": "minecraft:item", "name": f"{NS}:{leaves}",
             "conditions": [{"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}}]},
            {"type": "minecraft:item", "name": "minecraft:stick",
             "conditions": [{"condition": "minecraft:random_chance", "chance": 0.06}]},
            {"type": "minecraft:item", "name": "minecraft:apple",
             "conditions": [{"condition": "minecraft:random_chance", "chance": 0.01}]}]}]}]})
    # le tronc donne des planches : sans ca, pas de bateau pour changer d'ile
    write(DATA / NS / f"recipe/{key}_planks.json", {"type": "minecraft:crafting_shapeless", "category": "building",
                                                    "ingredients": [{"item": f"{NS}:{log}"}],
                                                    "result": {"id": f"minecraft:{island['planks']}", "count": 4}})


def colour_files(island, rng):
    """Les feuillages de couleur de l'ile arc-en-ciel."""
    key = island["key"]
    for name, colour, _ in island["colours"]:
        leaves = f"{key}_leaves_{name}"
        img = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                roll = rng.random()
                base = colour if roll < 0.5 else (mix(colour, (0, 0, 0), 0.16) if roll < 0.8 else mix(colour, (255, 255, 255), 0.3))
                img.putpixel((x, y), grain(rng, base, 8) + (0 if rng.random() < 0.18 else 255,))
        save(img, f"block/{leaves}")
        write(ASSETS / f"models/block/{leaves}.json", {"parent": "minecraft:block/leaves", "render_type": "minecraft:cutout_mipped",
                                                       "textures": {"all": f"{NS}:block/{leaves}"}})
        write(ASSETS / f"models/item/{leaves}.json", {"parent": f"{NS}:block/{leaves}"})
        write(ASSETS / f"blockstates/{leaves}.json", {"variants": {"": {"model": f"{NS}:block/{leaves}"}}})
        write(DATA / NS / f"loot_table/blocks/{leaves}.json", {"type": "minecraft:block", "pools": [
            {"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{NS}:{leaves}"}],
             "conditions": [{"condition": "minecraft:match_tool", "predicate": {"items": "minecraft:shears"}}]}]})


def tags():
    soils = [f"{NS}:{i['key']}_soil" for i in ISLANDS]
    logs = [f"{NS}:{i['key']}_log" for i in ISLANDS]
    leaves = [f"{NS}:{i['key']}_leaves" for i in ISLANDS]
    leaves += [f"{NS}:{i['key']}_leaves_{name}" for i in ISLANDS for name, _, _ in i["colours"]]
    flowers = [f"{NS}:{i['key']}_flower" for i in ISLANDS]

    logs += forests.names("log")
    leaves += forests.names("leaves")
    flowers += forests.names("flower") + details.names("flower")
    soils += details.names("soil")
    logs += details.names("log", "pole")
    leaves += details.names("leaves")

    def tag(kind, name, values):
        write(DATA / f"minecraft/tags/{kind}/{name}.json", {"values": values})

    for name in ("dirt", "animals_spawnable_on", "rabbits_spawnable_on", "wolves_spawnable_on", "foxes_spawnable_on",
                 "frogs_spawnable_on", "parrots_spawnable_on", "goats_spawnable_on", "armadillo_spawnable_on",
                 "mineable/shovel"):
        tag("block", name, soils)
    tag("block", "mooshrooms_spawnable_on", [f"{NS}:champignons_soil"])
    tag("block", "sand", [f"{NS}:desert_soil", f"{NS}:corail_soil"])
    tag("block", "mineable/pickaxe", details.names("rock", "slab", "cube")
        + [f"{NS}:{b['name']}" for b in sea.entries() if b["kind"] in ("coral", "reefrock")])
    tag("block", "mineable/shovel", soils + [f"{NS}:{b['name']}" for b in sea.entries() if b["kind"] == "seasoil"])
    for kind in ("block", "item"):
        tag(kind, "slabs", details.names("slab"))
        tag(kind, "tall_flowers", details.names("tall"))
        tag(kind, "logs_that_burn", logs)
        tag(kind, "leaves", leaves)
        tag(kind, "small_flowers", flowers)


# --------------------------------------------------------------------------- generation

def placed(name, feature, *placement):
    write(DATA / NS / f"worldgen/placed_feature/{name}.json", {"feature": feature, "placement": list(placement)})


def configured(name, content):
    write(DATA / NS / f"worldgen/configured_feature/{name}.json", content)


def count(amount):
    if isinstance(amount, str):
        return {"type": "minecraft:rarity_filter", "chance": int(amount.split(":")[1])}
    return {"type": "minecraft:count", "count": amount}


IN_SQUARE = {"type": "minecraft:in_square"}
BIOME = {"type": "minecraft:biome"}
SURFACE = {"type": "minecraft:heightmap", "heightmap": "MOTION_BLOCKING"}


def patch(name, block, chance, tries=40, spread=6, properties=None):
    state = {"Name": block}
    if properties:
        state["Properties"] = properties
    configured(name, {"type": "minecraft:random_patch", "config": {
        "tries": tries, "xz_spread": spread, "y_spread": 2,
        "feature": {"feature": {"type": "minecraft:simple_block", "config": {
            "to_place": {"type": "minecraft:simple_state_provider", "state": state}}},
            "placement": [{"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:all_of", "predicates": [
                {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"},
                {"type": "minecraft:matching_block_tag", "offset": [0, -1, 0], "tag": "minecraft:dirt"}]}}]}}})
    placed(name, f"{NS}:{name}", count(chance), IN_SQUARE, SURFACE, BIOME)


# l'ordre est le meme dans tous les biomes, sinon le jeu refuse le monde
ORES = ["ore_dirt", "ore_gravel", "ore_granite_upper", "ore_granite_lower", "ore_diorite_upper", "ore_diorite_lower",
        "ore_andesite_upper", "ore_andesite_lower", "ore_tuff", "ore_coal_upper", "ore_coal_lower", "ore_iron_upper",
        "ore_iron_middle", "ore_iron_small", "ore_gold", "ore_gold_lower", "ore_redstone", "ore_redstone_lower",
        "ore_diamond", "ore_diamond_medium", "ore_diamond_large", "ore_diamond_buried", "ore_lapis",
        "ore_lapis_buried", "ore_copper"]
VANILLA_PLANTS = ["bamboo_light", "vines", "patch_large_fern", "patch_tall_grass_2", "patch_grass_plain",
                  "patch_grass_normal", "patch_grass_jungle", "patch_grass_savanna", "flower_default", "flower_meadow",
                  "flower_flower_forest", "patch_dead_bush_2", "brown_mushroom_normal", "red_mushroom_normal",
                  "patch_sugar_cane", "patch_sugar_cane_desert", "patch_cactus_desert", "patch_waterlily"]
OWN_PLANTS = ["citrouilles", "melons", "baies", "amethystes", "os", "champignons_geants"]
# pas de grottes dans les iles
CARVERS = {}

MONSTERS = [("spider", 100, 4), ("zombie", 95, 4), ("skeleton", 100, 4), ("creeper", 100, 4), ("enderman", 10, 2), ("witch", 5, 1)]


def spawners(creatures=(), monsters=(), water=(), fish=(), bare=False):
    def entries(items):
        return [{"type": name if ":" in name else f"minecraft:{name}", "weight": weight, "minCount": 1 if group < 3 else 2, "maxCount": group}
                for name, weight, group in items]

    return {"creature": entries(creatures), "monster": entries(monsters), "ambient": [] if bare else entries([("bat", 10, 8)]),
            "water_creature": entries(water), "water_ambient": entries(fish),
            "underground_water_creature": [] if bare else entries([("glow_squid", 10, 4)]), "axolotls": [], "misc": []}


def particle(spec):
    if spec.startswith("dust:"):
        rgb = [float(v) for v in spec[5:].split(",")]
        return {"options": {"type": "minecraft:dust", "color": rgb, "scale": 1.0}, "probability": 0.004}
    if "@" in spec:
        name, chance = spec.split("@")
        return {"options": {"type": f"minecraft:{name}"}, "probability": float(chance)}
    density = {"ash": 0.04, "white_ash": 0.03, "cherry_leaves": 0.006, "snowflake": 0.006, "spore_blossom_air": 0.012}
    return {"options": {"type": f"minecraft:{spec}"}, "probability": density.get(spec, 0.0025)}


def biome(name, island_effects, temperature, rain, spawns, steps, creature_probability=0.2, **more):
    write(DATA / NS / f"worldgen/biome/{name}.json", {**more,
        "has_precipitation": rain > 0, "temperature": temperature, "downfall": rain,
        "creature_spawn_probability": creature_probability,
        "effects": island_effects, "spawners": spawns, "spawn_costs": {},
        "carvers": CARVERS, "features": steps})


def tree_state(name, **properties):
    state = {"Name": name}
    if properties:
        state["Properties"] = properties
    return state


def features():
    patch("citrouilles", "minecraft:pumpkin", "rare:12", tries=24, spread=5)
    patch("melons", "minecraft:melon", "rare:6", tries=24, spread=5)
    patch("baies", "minecraft:sweet_berry_bush", "rare:5", tries=32, spread=5, properties={"age": "3"})
    configured("amethystes", {"type": f"{NS}:island_tree", "config": {
        "shape": "amethyste", "log": tree_state("minecraft:amethyst_block"), "leaves": tree_state("minecraft:budding_amethyst")}})
    placed("amethystes", f"{NS}:amethystes", count("rare:3"), IN_SQUARE, {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, BIOME)
    configured("os", {"type": f"{NS}:island_tree", "config": {
        "shape": "squelette", "log": tree_state("minecraft:bone_block", axis="y"), "leaves": tree_state("minecraft:bone_block", axis="y")}})
    placed("os", f"{NS}:os", count("rare:40"), IN_SQUARE, {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, BIOME)
    placed("champignons_geants", "minecraft:huge_brown_mushroom", count("rare:4"), IN_SQUARE,
           {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, BIOME)
    for forest in ("elfique", "cypres", "sombre"):
        configured(f"foret_{forest}", {"type": f"{NS}:foret_{forest}", "config": {}})
        placed(f"foret_{forest}", f"{NS}:foret_{forest}")
    configured("sucreries", {"type": f"{NS}:sucreries", "config": {}})
    placed("sucreries", f"{NS}:sucreries")
    for key, *_ in SEAS:
        configured(f"mer_{key}", {"type": f"{NS}:mer_{key}", "config": {}})
        placed(f"mer_{key}", f"{NS}:mer_{key}")
    for name in ("epaves", "tonneaux", "squelettes_mer", "squelettes_terre", "temples", "volcans_sous_marins", "champs_de_glace"):
        configured(name, {"type": f"{NS}:{name}", "config": {}})
        placed(name, f"{NS}:{name}")
    configured("lac_de_lave", {"type": f"{NS}:crater", "config": {}})
    placed("lac_de_lave", f"{NS}:lac_de_lave", BIOME)


def island_biome(island):
    key = island["key"]
    trees = []
    for index, (shape, amount) in enumerate(island["trees"]):
        name = f"{key}_tree_{index}"
        config = {"shape": shape, "log": tree_state(f"{NS}:{key}_log", axis="y"),
                  "leaves": tree_state(f"{NS}:{key}_leaves", persistent="true", distance="1", waterlogged="false")}
        configured(name, {"type": f"{NS}:island_tree", "config": config})
        placed(name, f"{NS}:{name}", count(amount), IN_SQUARE,
               {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
               {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, BIOME)
        trees.append(f"{NS}:{name}")
    for colour, _, shape in ([] if key in details.ISLANDS else island["colours"]):
        name = f"{key}_tree_{colour}"
        config = {"shape": shape, "log": tree_state(f"{NS}:{key}_log", axis="y"),
                  "leaves": tree_state(f"{NS}:{key}_leaves_{colour}", persistent="true", distance="1", waterlogged="false")}
        configured(name, {"type": f"{NS}:island_tree", "config": config})
        placed(name, f"{NS}:{name}", count("rare:5"), IN_SQUARE,
               {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
               {"type": "minecraft:heightmap", "heightmap": "OCEAN_FLOOR"}, BIOME)
        trees.append(f"{NS}:{name}")
    patch(f"{key}_flowers", f"{NS}:{key}_flower", 1, tries=36, spread=7)

    vegetal = [f"{NS}:foret_{island['forest']}"] if island["forest"] else []
    if key in details.ISLANDS:
        configured(f"decor_{key}", {"type": f"{NS}:decor", "config": {"island": key}})
        placed(f"decor_{key}", f"{NS}:decor_{key}")
        vegetal += [f"{NS}:decor_{key}"]
    # les sucreries geantes passent avant les arbres, qui ne poussent pas dessus
    if key == "bonbons":
        vegetal += [f"{NS}:sucreries"]
    vegetal += trees + [f"{NS}:{key}_flowers"]
    vegetal += [f"{NS}:{name}" for name in OWN_PLANTS if name in island["plants"]]
    vegetal += [f"minecraft:{name}" for name in VANILLA_PLANTS if name in island["plants"]]
    # les squelettes passent apres tout : ils font une clairiere dans la foret
    if key == "prehistoire":
        vegetal += [f"{NS}:squelettes_terre"]
    steps = [[], [f"{NS}:lac_de_lave"] if island["relief"] == "volcan" else [], ["minecraft:amethyst_geode"], [], [], [],
             [f"minecraft:{ore}" for ore in ORES], [], ["minecraft:spring_water"], vegetal,
             ["minecraft:freeze_top_layer"]]
    effects = {"sky_color": island["sky"], "fog_color": island["fog"], "water_color": island["water"],
               "water_fog_color": island["water_fog"], "grass_color": island["grass"], "foliage_color": island["foliage"],
               "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "block_search_extent": 8, "offset": 2.0}}
    if island["particle"]:
        effects["particle"] = particle(island["particle"])
    monsters = MONSTERS + island["monsters"]
    biome(key, effects, island["temp"], island["rain"], spawners(
        island["creatures"], monsters, water=[("squid", 4, 4)], fish=[("cod", 10, 6), ("salmon", 6, 4)]), steps)


# les mers : meme ordre que l'enum Terrain.Sea. (cle, francais, anglais, eau, brouillard sous l'eau, sol, dessous, plantes
# vanilla, poissons)
SEAS = [
    ("ocean", "Océan de Grand Line", "Grand Line Ocean", 0x2B7FD8, 0x08285A, None, None, [],
     [("cod", 15, 6), ("salmon", 10, 5)]),
    ("kelp_dore", "Forêt de kelp doré", "Golden Kelp Forest", 0x2FB5A0, 0x0B5551, "mer_vase", "mer_vase", [],
     [("cod", 20, 6), ("salmon", 12, 5)]),
    ("kelp_sombre", "Forêt de kelp sombre", "Dark Kelp Forest", 0x1F8A5A, 0x0A3B2A, "mer_vase", "mer_vase", [],
     [("cod", 20, 6), ("salmon", 8, 4)]),
    ("recif", "Récif de corail", "Coral Reef", 0x3FD9E8, 0x0E7C8C, "mer_sable_corail", "mer_roche_recif", ["sea_pickle"],
     [("tropical_fish", 40, 8), ("pufferfish", 10, 3), ("cod", 6, 4)]),
    ("haut_fond", "Haut-fond rocheux", "Rocky Shoal", 0x3AA8D8, 0x0F5F86, "mer_roche_recif", "mer_roche_recif", [],
     [("cod", 15, 6), ("tropical_fish", 10, 6), ("salmon", 6, 4)]),
    ("herbiers", "Prairie d'herbiers", "Seagrass Meadow", 0x38B88A, 0x0D5E50, None, None, ["seagrass_warm", "sea_pickle"],
     [("cod", 15, 6), ("salmon", 8, 4), ("tropical_fish", 8, 5)]),
    ("sable", "Plaine sableuse", "Sandy Plain", 0x45C6EE, 0x1A78A8, None, None, [],
     [("cod", 15, 6), ("salmon", 10, 5), ("pufferfish", 4, 3)]),
    ("icebergs", "Champ d'icebergs", "Iceberg Field", 0x3D6FD6, 0x16345E, "minecraft:gravel", "minecraft:gravel", [],
     [("cod", 15, 6), ("salmon", 16, 5)]),
    ("volcans_marins", "Volcans sous-marins", "Undersea Volcanoes", 0x3A6E9A, 0x321308, None, None, [],
     [("cod", 6, 4)]),
    ("ilot", "Micro-île", "Tiny Isle", 0x45C6EE, 0x1A78A8, "minecraft:sand", "minecraft:sandstone", [],
     [("cod", 15, 6), ("tropical_fish", 10, 5)]),
]


SEA_STRUCTURES = [f"{NS}:{name}" for name in ("volcans_sous_marins", "epaves", "tonneaux", "squelettes_mer", "temples", "champs_de_glace")]


EXTRA_WATER = {
    "ocean": [("manta", 6, 1), ("sunfish", 4, 1), ("angler", 3, 1), ("jelly_moon", 8, 4), ("jelly_lantern", 6, 3)],
    "kelp_dore": [("arapaima", 6, 1), ("jelly_moon", 4, 3)],
    "kelp_sombre": [("jelly_bell", 10, 4), ("jelly_lantern", 8, 4), ("angler", 5, 1)],
    "recif": [("crab_red", 10, 3), ("crab_spider", 5, 2), ("jelly_moon", 4, 3)],
    "haut_fond": [("crab_red", 10, 3), ("crab_spider", 6, 2)],
    "herbiers": [("manta", 5, 1), ("arapaima", 5, 1)],
    "sable": [("crab_red", 8, 3), ("crab_spider", 6, 2)],
    "icebergs": [("jelly_bell", 5, 3), ("sunfish", 3, 1)],
    "volcans_marins": [("angler", 6, 1), ("jelly_lantern", 8, 4), ("crab_spider", 6, 2)],
    "ilot": [("crab_red", 8, 3), ("jelly_moon", 4, 3)],
}
EXTRA_FISH = {
    "ocean": [],
    "kelp_dore": [("seahorse", 8, 3)],
    "kelp_sombre": [],
    "recif": [("puffer", 12, 3), ("angel", 14, 4), ("tang", 16, 5), ("starfish", 10, 2)],
    "haut_fond": [("puffer", 8, 2), ("tang", 10, 4), ("starfish", 8, 2), ("seahorse", 6, 2)],
    "herbiers": [("seahorse", 12, 4)],
    "sable": [("starfish", 10, 2)],
    "ilot": [("puffer", 8, 2), ("angel", 8, 3), ("starfish", 6, 2)],
}
ZONE_WATER = {
    "ocean": [("onepiecemod:fish_shark", 5, 2), ("onepiecemod:fish_dolphin", 10, 4), ("onepiecemod:fish_tuna", 14, 5), ("onepiecemod:fish_ray", 6, 2),
              ("onepiecemod:fish_pelican", 6, 1), ("onepiecemod:fish_octopus", 3, 1)],
    "kelp_dore": [("onepiecemod:fish_tuna", 10, 5), ("onepiecemod:fish_dolphin", 4, 3), ("onepiecemod:fish_eel", 8, 2),
                  ("onepiecemod:fish_octopus", 5, 1), ("onepiecemod:fish_ray", 4, 1)],
    "kelp_sombre": [("onepiecemod:fish_eel", 12, 2), ("onepiecemod:fish_moray", 6, 1), ("onepiecemod:fish_octopus", 8, 1),
                    ("onepiecemod:fish_pelican", 5, 1), ("onepiecemod:fish_shark", 3, 1)],
    "recif": [("onepiecemod:fish_moray", 8, 1), ("onepiecemod:fish_octopus", 5, 1), ("onepiecemod:fish_ray", 5, 1),
              ("onepiecemod:fish_shark", 2, 2), ("onepiecemod:fish_lobster", 10, 2)],
    "haut_fond": [("onepiecemod:fish_lobster", 12, 3), ("onepiecemod:fish_octopus", 4, 1), ("onepiecemod:fish_moray", 5, 1), ("onepiecemod:fish_ray", 4, 1)],
    "herbiers": [("onepiecemod:fish_ray", 8, 2), ("onepiecemod:fish_dolphin", 5, 3), ("onepiecemod:fish_tuna", 8, 4), ("onepiecemod:fish_lobster", 4, 2)],
    "sable": [("onepiecemod:fish_ray", 10, 2), ("onepiecemod:fish_lobster", 8, 2), ("onepiecemod:fish_shark", 3, 1), ("onepiecemod:fish_octopus", 3, 1)],
    "icebergs": [("onepiecemod:fish_shark", 5, 1), ("onepiecemod:fish_tuna", 8, 4)],
    "volcans_marins": [("onepiecemod:fish_eel", 8, 2), ("onepiecemod:fish_moray", 6, 1)],
    "ilot": [("onepiecemod:fish_dolphin", 5, 3), ("onepiecemod:fish_lobster", 6, 2), ("onepiecemod:fish_ray", 4, 1)],
}
ZONE_FISH = {
    "recif": [("onepiecemod:fish_clown", 30, 8), ("onepiecemod:fish_common", 12, 6)],
    "haut_fond": [("onepiecemod:fish_clown", 12, 5), ("onepiecemod:fish_common", 16, 6)],
    "ilot": [("onepiecemod:fish_clown", 12, 5), ("onepiecemod:fish_common", 14, 6)],
}


# les poissons du jeu de base, en plus des notres
VANILLA_WATER = [("minecraft:squid", 8, 4)]
VANILLA_FISH = [("minecraft:cod", 16, 6), ("minecraft:salmon", 10, 5), ("minecraft:tropical_fish", 16, 8), ("minecraft:pufferfish", 5, 2)]


def sea_biomes():
    for key, _, _, water, fog, _, _, plants, fish in SEAS:
        steps = [[], [], [], [], [], [], [f"minecraft:{ore}" for ore in ORES], [], [],
                 [f"minecraft:{p}" for p in plants] + [f"{NS}:mer_{key}"] + SEA_STRUCTURES, []]
        effects = {"sky_color": 0x78A7FF, "fog_color": 0xC0D8FF, "water_color": water, "water_fog_color": fog,
                   "mood_sound": {"sound": "minecraft:ambient.cave", "tick_delay": 6000, "block_search_extent": 8, "offset": 2.0}}
        cold = key == "icebergs"
        if cold:
            effects.update(sky_color=0x9DB8E0, fog_color=0xDCE8F4)
        if key == "volcans_marins":
            effects.update(particle=particle("ash@0.012"))
        # comme l'ocean gele du jeu : il neige, et l'eau ne gele que par endroits
        biome(key, effects, 0.0 if cold else 0.8, 0.5, spawners(creatures=[("polar_bear", 6, 2)] if cold else [],
            water=ZONE_WATER.get(key, []) + [(f"onepiecemod:fish_{n}", w, g) for n, w, g in EXTRA_WATER.get(key, [])] + VANILLA_WATER
            + ([("minecraft:glow_squid", 10, 4)] if key == "kelp_sombre" else []),
            fish=ZONE_FISH.get(key, [("onepiecemod:fish_common", 14, 6)]) + [(f"onepiecemod:fish_{n}", w, g) for n, w, g in EXTRA_FISH.get(key, [])] + VANILLA_FISH, bare=True), steps, 0.12 if cold else 0.0,
            **({"temperature_modifier": "frozen"} if cold else {}))


def surface_rule():
    def block(name, **properties):
        return {"type": "minecraft:block", "result_state": tree_state(name, **properties)}

    def when(condition, rule):
        return {"type": "minecraft:condition", "if_true": condition, "then_run": rule}

    def sequence(*rules):
        return {"type": "minecraft:sequence", "sequence": list(rules)}

    def no(condition):
        return {"type": "minecraft:not", "invert": condition}

    under = {"type": "minecraft:stone_depth", "offset": 0, "add_surface_depth": True, "secondary_depth_range": 0, "surface_type": "floor"}
    floor = {"type": "minecraft:stone_depth", "offset": 0, "add_surface_depth": False, "secondary_depth_range": 0, "surface_type": "floor"}
    dry = {"type": "minecraft:water", "offset": -1, "surface_depth_multiplier": 0, "add_stone_depth": False}

    def above(y):
        return {"type": "minecraft:y_above", "anchor": {"absolute": y}, "surface_depth_multiplier": 0, "add_stone_depth": False}

    shores = {"sand": "minecraft:sand", "black": "minecraft:black_concrete_powder", "gravel": "minecraft:gravel"}
    unders = {"dirt": "minecraft:dirt", "sandstone": "minecraft:smooth_sandstone", "stone": "minecraft:stone", "calcite": "minecraft:calcite",
              "tuff": "minecraft:tuff"}
    rules = []
    for island in ISLANDS:
        key = island["key"]
        is_here = {"type": "minecraft:biome", "biome_is": [f"{NS}:{key}"]}
        shore = block(shores[island["shore"]])
        land = sequence(when(dry, block(f"{NS}:{key}_soil")), block(unders[island["under"]]))
        # le haut de la plage a un bord irregulier
        ragged = {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": 0.0, "max_threshold": 10.0}
        parts = [when(floor, sequence(
            when(above(island["beach"]), land),
            when(above(island["beach"] - 1), when(ragged, land)),
            shore)),
            when(under, sequence(when(above(island["beach"] - 2), block(unders[island["under"]])), shore))]
        if key == "marie_joie":
            # la roche rouge de Red Line
            parts.append(when(above(72), when(no(above(135)), block("minecraft:red_terracotta"))))
        rules.append(when(is_here, sequence(*parts)))
    for key, _, _, _, _, ground, under_block, _, _ in SEAS:
        if ground:
            here = {"type": "minecraft:biome", "biome_is": [f"{NS}:{key}"]}
            rules.append(when(here, sequence(when(floor, block(ground if ":" in ground else f"{NS}:{ground}")),
                                                  when(under, block(under_block if ":" in under_block else f"{NS}:{under_block}")))))
    rules.append(when(floor, sequence(
        when({"type": "minecraft:noise_threshold", "noise": "minecraft:gravel", "min_threshold": 0.5, "max_threshold": 10.0},
             block("minecraft:gravel")),
        block("minecraft:sand"))))
    rules.append(when(under, block("minecraft:sand")))
    return sequence(
        when({"type": "minecraft:vertical_gradient", "random_name": "minecraft:bedrock_floor",
              "true_at_and_below": {"above_bottom": 0}, "false_at_and_above": {"above_bottom": 5}}, block("minecraft:bedrock")),
        when({"type": "minecraft:above_preliminary_surface"}, sequence(*rules)),
        when({"type": "minecraft:vertical_gradient", "random_name": "minecraft:deepslate",
              "true_at_and_below": {"absolute": 0}, "false_at_and_above": {"absolute": 8}}, block("minecraft:deepslate", axis="y")))


def dimension():
    def noise(name, xz, y):
        return {"type": "minecraft:noise", "noise": f"minecraft:{name}", "xz_scale": xz, "y_scale": y}

    height = {"type": f"{NS}:islands"}
    write(DATA / NS / "worldgen/noise_settings/grand_line.json", {
        "sea_level": 63, "disable_mob_generation": False, "aquifers_enabled": False, "ore_veins_enabled": False,
        "legacy_random_source": False,
        "default_block": {"Name": "minecraft:stone"}, "default_fluid": {"Name": "minecraft:water", "Properties": {"level": "0"}},
        "noise": {"min_y": -64, "height": 384, "size_horizontal": 1, "size_vertical": 2},
        "noise_router": {
            "barrier": noise("aquifer_barrier", 1.0, 0.5),
            "fluid_level_floodedness": noise("aquifer_fluid_level_floodedness", 1.0, 0.67),
            "fluid_level_spread": noise("aquifer_fluid_level_spread", 1.0, 0.7142857142857143),
            "lava": noise("aquifer_lava", 1.0, 1.0),
            "temperature": 0.0, "vegetation": 0.0, "continents": 0.0, "erosion": 0.0, "depth": 0.0, "ridges": 0.0,
            "initial_density_without_jaggedness": height,
            "final_density": {"type": "minecraft:interpolated", "argument": height},
            "vein_toggle": 0.0, "vein_ridged": 0.0, "vein_gap": 0.0},
        "spawn_target": [],
        "surface_rule": surface_rule()})
    write(DATA / NS / "dimension_type/grand_line.json", {
        "ultrawarm": False, "natural": True, "piglin_safe": False, "has_raids": True,
        "monster_spawn_light_level": {"type": "minecraft:uniform", "min_inclusive": 0, "max_inclusive": 7},
        "monster_spawn_block_light_limit": 0, "ambient_light": 0.22, "logical_height": 384,
        "infiniburn": "#minecraft:infiniburn_overworld", "effects": "minecraft:overworld", "coordinate_scale": 1.0,
        "bed_works": True, "respawn_anchor_works": False, "min_y": -64, "height": 384,
        "has_skylight": True, "has_ceiling": False})
    write(DATA / NS / "dimension/grand_line.json", {
        "type": f"{NS}:grand_line",
        "generator": {"type": "minecraft:noise", "settings": f"{NS}:grand_line",
                      "biome_source": {"type": f"{NS}:grand_line", "seas": [f"{NS}:{sea[0]}" for sea in SEAS],
                                       "islands": [f"{NS}:{i['key']}" for i in ISLANDS]}}})


def table():
    """La liste lue par le code Java (hors des dossiers de donnees du jeu)."""
    write(ROOT / "onepiece_islands.json", [{
        "id": i["id"], "key": i["key"], "x": i["x"], "z": i["z"], "radius": i["radius"], "relief": i["relief"],
        "sound": i["sound"], "flowerLight": i["flower_light"], "leafLight": i["leaf_light"],
        "extraLeaves": [f"{i['key']}_leaves_{name}" for name, _, _ in i["colours"]],
        "forest": i["forest"] or "",
        "color": "%06x" % (i["soil"][0][0] << 16 | i["soil"][0][1] << 8 | i["soil"][0][2])} for i in ISLANDS])


def book_texture():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    rng = random.Random(7)
    for y in range(2, 15):
        for x in range(3, 14):
            colour = (246, 234, 200) if x == 13 or y == 14 else (150, 40, 30)
            if x == 3:
                colour = (100, 24, 20)
            img.putpixel((x, y), grain(rng, colour, 8) + (255,))
    # une tete de mort au chapeau de paille
    for x, y in ((7, 6), (8, 6), (9, 6), (7, 7), (9, 7), (7, 8), (8, 8), (9, 8), (8, 9), (6, 10), (10, 10), (7, 11), (9, 11),
                 (8, 11)):
        img.putpixel((x, y), (248, 246, 236, 255))
    for x, y in ((8, 7),):
        img.putpixel((x, y), (60, 20, 18, 255))
    for x in range(5, 12):
        img.putpixel((x, 5), (232, 190, 70, 255))
    for x in range(7, 10):
        img.putpixel((x, 4), (232, 190, 70, 255))
        img.putpixel((x, 3), (210, 60, 40, 255) if x != 8 else (232, 190, 70, 255))
    save(img, "item/adventure_book")
    write(ASSETS / "models/item/adventure_book.json", {"parent": "minecraft:item/generated",
                                                       "textures": {"layer0": f"{NS}:item/adventure_book"}})


def lang():
    words = {
        "item.onepiecemod.adventure_book": ("Livre de l'Aventure", "Book of Adventure"),
        "itemGroup.onepiecemod.islands": ("One Piece : les îles", "One Piece: islands"),
        "onepiecemod.book.tooltip": ("Clic droit : partir pour Grand Line (sans retour)", "Right-click: leave for the Grand Line (no way back)"),
        "onepiecemod.book.already": ("Vous êtes déjà sur Grand Line.", "You are already on the Grand Line."),
        "onepiecemod.book.depart": ("Bienvenue sur Grand Line !", "Welcome to the Grand Line!"),
        "onepiecemod.island.subtitle": ("Île %s", "Island %s"),
        "onepiecemod.island.unknown": ("Cette île n'existe pas.", "No such island."),
    }
    for key, fr, en, *_ in SEAS:
        words[f"biome.onepiecemod.{key}"] = (fr, en)
    for island in ISLANDS:
        key = island["key"]
        words[f"biome.onepiecemod.{key}"] = (island["fr"], island["en"])
        for kind, fr, en in zip(("soil", "log", "leaves", "flower"), island["names"],
                                ("ground", "log", "leaves", "flower")):
            words[f"block.onepiecemod.{key}_{kind}"] = (fr, f"{island['en']} {en}")
        for name, _, _ in island["colours"]:
            words[f"block.onepiecemod.{key}_leaves_{name}"] = (f"Feuillage {name}", f"{island['en']} {name} leaves")
    words.update(forests.lang())
    words.update(details.lang())
    return words


def prune(start):
    """Retire les fichiers d'iles qui n'ont pas ete regeneres : ils citeraient des blocs disparus."""
    keys = "|".join(sorted((i["key"] for i in ISLANDS), key=len, reverse=True))
    mine = re.compile(rf"^(decor_)?({keys}|sauvage|brumes|ombres)(_|\.)")
    for folder in (ASSETS / "blockstates", ASSETS / "models", ASSETS / "textures/block", DATA / NS / "loot_table/blocks",
                   DATA / NS / "recipe", DATA / NS / "worldgen/configured_feature", DATA / NS / "worldgen/placed_feature"):
        for path in folder.rglob("*"):
            if path.is_file() and mine.match(path.name) and path.stat().st_mtime < start:
                path.unlink()
                print("retire", path.name)


def loot_tables():
    """Le butin des coffres d'epaves, des tonneaux de cargaison et des coffres des micro-iles."""
    def item(name, weight, low=1, high=1):
        entry = {"type": "minecraft:item", "name": f"minecraft:{name}", "weight": weight}
        if high > 1:
            entry["functions"] = [{"function": "minecraft:set_count", "count": {"min": low, "max": high}}]
        return entry

    tables = {
        "wreck": (5, 9, [item("bread", 12, 2, 6), item("cooked_cod", 10, 2, 5), item("apple", 8, 2, 5), item("gold_nugget", 14, 3, 12),
                         item("iron_nugget", 12, 4, 14), item("iron_ingot", 8, 1, 4), item("gold_ingot", 6, 1, 3), item("string", 10, 2, 6),
                         item("lead", 4), item("arrow", 8, 4, 16), item("coal", 9, 3, 9), item("paper", 8, 2, 6),
                         item("book", 5, 1, 3), item("compass", 5), item("clock", 3), item("map", 5), item("emerald", 5, 1, 4),
                         item("golden_apple", 2), item("diamond", 2, 1, 2), item("ender_pearl", 2, 1, 2), item("name_tag", 3),
                         item("lantern", 4), item("spyglass", 3), item("tnt", 3, 1, 3), item("gunpowder", 8, 2, 8),
                         item("experience_bottle", 2, 1, 3), item("nautilus_shell", 2), item("heart_of_the_sea", 1)]),
        "cargo": (1, 4, [item("bread", 12, 2, 8), item("cooked_beef", 8, 2, 6), item("potato", 8, 3, 9), item("carrot", 8, 3, 9),
                         item("wheat", 8, 4, 12), item("sugar", 6, 3, 8), item("cocoa_beans", 6, 3, 8), item("gunpowder", 7, 3, 9),
                         item("gold_nugget", 8, 3, 10), item("iron_nugget", 8, 3, 12), item("iron_ingot", 4, 1, 3), item("emerald", 3, 1, 2),
                         item("string", 8, 3, 8), item("white_wool", 6, 3, 8), item("oak_planks", 6, 4, 12),
                         item("arrow", 6, 4, 14), item("glass_bottle", 5, 2, 5), item("gold_ingot", 2), item("diamond", 1), item("golden_apple", 1)]),
        "islet": (4, 7, [item("gold_ingot", 14, 2, 6), item("gold_block", 3), item("emerald", 10, 2, 6), item("diamond", 6, 1, 3),
                         item("iron_ingot", 10, 2, 6), item("golden_apple", 4), item("enchanted_golden_apple", 1), item("ender_pearl", 5, 1, 3),
                         item("map", 6), item("compass", 5), item("spyglass", 4), item("heart_of_the_sea", 2), item("nautilus_shell", 4, 1, 2),
                         item("cooked_salmon", 10, 3, 8), item("melon_slice", 8, 4, 10), item("experience_bottle", 4, 2, 5)]),
    }

    tables["temple"] = (6, 10, [item("gold_ingot", 14, 3, 9), item("gold_block", 5, 1, 2), item("diamond", 9, 1, 4), item("emerald", 12, 3, 9), item("lapis_lazuli", 8, 4, 12),
                                item("prismarine_crystals", 10, 4, 12), item("prismarine_shard", 10, 4, 12), item("sea_lantern", 6, 1, 4), item("nautilus_shell", 7, 1, 3),
                                item("heart_of_the_sea", 4), item("trident", 3), item("golden_apple", 7, 1, 2), item("enchanted_golden_apple", 1), item("experience_bottle", 9, 3, 9),
                                item("ender_pearl", 6, 1, 3), item("saddle", 3), item("sponge", 5, 1, 3), item("netherite_scrap", 2), item("totem_of_undying", 1)])

    drops = {"tuna": ("cod", 1, 3), "dolphin": ("cod", 1, 2), "eel": ("salmon", 1, 2), "ray": ("cod", 1, 3), "common": ("cod", 1, 1),
             "lobster": ("cod", 1, 2), "clown": ("tropical_fish", 1, 1), "shark": ("cod", 2, 4), "moray": ("salmon", 1, 2),
             "pelican": ("ink_sac", 1, 2), "octopus": ("ink_sac", 1, 3),
             "jelly_moon": ("glow_ink_sac", 1, 1), "jelly_bell": ("slime_ball", 1, 2), "jelly_lantern": ("glow_ink_sac", 1, 2),
             "crab_red": ("prismarine_shard", 1, 2), "crab_spider": ("prismarine_shard", 1, 3), "puffer": ("pufferfish", 1, 1),
             "manta": ("cod", 3, 6), "arapaima": ("salmon", 2, 4), "seahorse": ("prismarine_crystals", 1, 1), "starfish": ("prismarine_shard", 1, 1),
             "sunfish": ("cod", 3, 5), "angler": ("glowstone_dust", 1, 3), "angel": ("tropical_fish", 1, 1), "tang": ("tropical_fish", 1, 1)}
    for name, (item, low, high) in drops.items():
        pools = [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"minecraft:{item}", "functions": [
            {"function": "minecraft:set_count", "count": {"min": low, "max": high}}]}]}]
        if name == "shark":
            pools.append({"rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": 0.25}],
                          "entries": [{"type": "minecraft:item", "name": "minecraft:iron_nugget"}]})
        if name in ("moray", "eel"):
            pools.append({"rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": 0.15}],
                          "entries": [{"type": "minecraft:item", "name": "minecraft:gold_nugget"}]})
        write(DATA / NS / f"loot_table/entities/fish_{name}.json", {"type": "minecraft:entity", "pools": pools})
    write(DATA / NS / "loot_table/entities/sea_kraken.json", {"type": "minecraft:entity", "pools": [
        {"rolls": 1, "entries": [{"type": "minecraft:item", "name": "minecraft:ink_sac", "functions": [
            {"function": "minecraft:set_count", "count": {"min": 8, "max": 16}}]}]},
        {"rolls": 1, "conditions": [{"condition": "minecraft:random_chance", "chance": 0.3}],
         "entries": [{"type": "minecraft:item", "name": "minecraft:heart_of_the_sea"}]}]})
    for name, (low, high, entries) in tables.items():
        write(DATA / NS / f"loot_table/chests/{name}.json", {"type": "minecraft:chest", "pools": [
            {"rolls": {"min": low, "max": high}, "entries": entries}]})


def generate():
    assert len(ISLANDS) == 23
    start = time.time() - 1
    details.generate(ISLANDS)
    sweets.textures(save)
    sea.textures(save)
    for number, island in enumerate(ISLANDS):
        rng = random.Random(1000 + number)
        soil_textures(island, rng)
        log_textures(island, rng)
        leaf_textures(island, rng)
        flower_texture(island, rng)
        if island["key"] in details.ISLANDS:
            rich_textures(island, rng)
        for kind, source in island["copies"].items():
            target = {"log": f"{island['key']}_log", "log_top": f"{island['key']}_log_top",
                      "leaves": f"{island['key']}_leaves", "flower": f"{island['key']}_flower"}[kind]
            forests.texture(source, target)
        block_files(island)
        colour_files(island, rng)
        island_biome(island)
    forests.generate()
    sea_biomes()
    loot_tables()
    features()
    tags()
    dimension()
    table()
    book_texture()
    prune(start)
