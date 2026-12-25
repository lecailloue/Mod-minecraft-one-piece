#!/usr/bin/env python3
"""La carte de Grand Line, d'apres les points que le joueur a poses sur l'image : en rouge les petites iles, en vert les epaves, en bleu clair le
bord du monde. S'y ajoutent les temples, les volcans sous-marins et les champs d'icebergs. Ecrit onepiece_carte.txt, que lit world/Chart.java."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "src/main/resources"

# le bord du monde : ouest, est, nord, sud
BORD = (-11400, 12000, -69100, 4650)

# (x, z), du depart vers Laugh Tale
ILOTS = [
    (7760, 1310), (3320, 1240), (-3710, 500), (-8140, 440), (5010, -2070), (-6440, -2880),
    (2360, -3170), (-2080, -3250), (-660, -6620), (7880, -7040), (-3580, -7850), (2820, -8020),
    (-8650, -8810), (5210, -10340), (-6250, -11150), (2480, -11520), (-2580, -12500), (-190, -14850),
    (5120, -15880), (1620, -15910), (7880, -16070), (-6340, -16690), (-9840, -16710), (-3580, -16870),
    (5590, -19860), (1160, -19930), (-270, -20370), (-3780, -20420), (2480, -20560), (-5860, -20670),
    (-10310, -20750), (8570, -22480), (2860, -23250), (-8600, -24060), (200, -24380), (-4240, -24430),
    (10270, -25800), (-2540, -27740), (5720, -28230), (-5740, -29040), (660, -29200), (3050, -31540),
    (8070, -31720), (-8410, -32330), (320, -32710), (-4740, -33680), (10460, -34070), (-2360, -36020),
    (2970, -37060), (-540, -37110), (5720, -37260), (-8500, -37870), (-5740, -38050), (10380, -39610),
    (6870, -39640), (8860, -39960), (4420, -40020), (-2600, -40770), (-7040, -40830), (-2430, -41570),
    (-5940, -41580), (320, -41750), (6120, -43350), (-7830, -43620), (-5340, -44150), (3460, -44450),
    (-970, -44520), (-10520, -47030), (720, -47830), (8980, -48320), (-2480, -49110), (3930, -49280),
    (-7540, -50090), (6310, -51630), (-7710, -51990), (-5140, -52430), (3570, -52790), (-1480, -53780),
    (-10370, -55300), (920, -56100), (6230, -57150), (2730, -57180), (8980, -57350), (-5230, -57960),
    (-8740, -57990), (-2480, -58150), (-10450, -60830), (-7710, -61020), (830, -61640), (-2670, -61680),
    (3580, -61830), (9410, -65170), (4970, -65230), (-3510, -65920), (-7950, -65980), (6660, -68540),
    (11020, -68730)]

EPAVES = [
    (1990, -710), (-4520, -760), (-9190, -5890), (4250, -6490), (10320, -8420), (-680, -9520),
    (-3660, -12330), (-9540, -13620), (3420, -14570), (10490, -18360), (-2980, -22280), (4210, -25360),
    (-6660, -26820), (-9970, -27410), (10700, -29180), (-970, -33270), (6250, -33310), (-9780, -34200),
    (-6600, -34670), (1000, -40150), (-8700, -41150), (9760, -43980), (-9510, -44820), (-320, -47270),
    (5480, -47400), (-5760, -47560), (9050, -51620), (-9470, -52700), (-3260, -54660), (-6920, -56330),
    (610, -59040), (7850, -62220), (-4320, -63410), (-8930, -64560), (2460, -67460)]

# (forme : TempleDesigns, x, z, quarts de tour), du depart vers Laugh Tale, la ou le fond est plat et profond
TEMPLES = [
    ("colonnes_marbre", -3510, -3840, 1), ("torii_rouge", 10740, -11400, 2), ("pyramide_or", -9900, -11320, 0), ("rotonde_amethyste", 2530, -16270, 3),
    ("pyramide_mer", -3680, -28510, 1), ("torii_nuit", 8930, -36500, 1), ("rotonde_cuivre", -9250, -46390, 0), ("colonnes_gres", 3800, -60690, 3)]

# (x, z, rayon a la base, hauteur du bord du cratere : la mer est a 63), tout autour de l'ile du Volcan
VOLCANS = [
    (-7450, -19050, 105, 38), (-5600, -19000, 95, 33), (-7150, -20480, 120, 44), (-5430, -20120, 90, 30), (-8200, -19850, 165, 55),
    (-6480, -20900, 100, 41)]

# autour de l'ile des Neiges et de l'ile de Cristal : (x, z, debut, fin), en blocs depuis le milieu de l'ile
GLACE = [(0, -13000, 620, 1800), (0, -19500, 620, 1800)]


def generate():
    lines = ["# ecrit par tools/carte.py", "bord " + " ".join(map(str, BORD))]
    lines += [f"ilot {x} {z}" for x, z in ILOTS] + [f"epave {x} {z}" for x, z in EPAVES]
    lines += [f"temple {name} {x} {z} {turn}" for name, x, z, turn in TEMPLES]
    lines += [f"volcan {x} {z} {r} {top}" for x, z, r, top in VOLCANS] + [f"glace {x} {z} {a} {b}" for x, z, a, b in GLACE]
    (ROOT / "onepiece_carte.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")



def blocks():
    """Les deux blocs de lave du fond des mers : la lave et sa croute, avec les textures animees du jeu."""
    def write(path, content):
        path = ROOT / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for name, texture in (("mer_lave", "lava_still"), ("mer_croute", "magma")):
        write(f"assets/onepiecemod/blockstates/{name}.json", {"variants": {"": {"model": f"onepiecemod:block/{name}"}}})
        write(f"assets/onepiecemod/models/block/{name}.json", {"parent": "minecraft:block/cube_all", "textures": {"all": f"minecraft:block/{texture}"}})
        write(f"assets/onepiecemod/models/item/{name}.json", {"parent": f"onepiecemod:block/{name}"})
        write(f"data/onepiecemod/loot_table/blocks/{name}.json", {"type": "minecraft:block", "pools": [{
            "rolls": 1, "entries": [{"type": "minecraft:item", "name": f"onepiecemod:{name}"}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write("data/minecraft/tags/worldgen/biome/polar_bears_spawn_on_alternate_blocks.json", {"values": ["onepiecemod:icebergs"]})


if __name__ == "__main__":
    generate()
    blocks()
