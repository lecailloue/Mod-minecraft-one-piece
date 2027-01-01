"""Ecrit la nature d'Elyshimasi dans le mod : images, maillages, modeles, etats de blocs, objets, noms, et onepiece_nature.json lu par world/Nature.java.
Usage : python3 tools/vege/ecrire.py   (depuis la racine du mod)"""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from textures import TEX, DOSSIER; import gardien, sibylle, titan, pegase   # leurs matieres et leurs flammes s'ecrivent avec les autres
from plantes import P, SCULPTURES
from atelier import ANIM
RES = "src/main/resources/"; A = RES+"assets/onepiecemod/"; ID = "onepiecemod:"; TX = ID+"block/nature/"
def dump(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), separators=(",", ":"), ensure_ascii=False)
ESSENCES = [("cerisier", "cerisier", "Cherry"), ("olivier", "olivier", "Olive"), ("pin", "pin", "Pine"), ("cypres", "cyprès", "Cypress"), ("erable", "érable", "Maple"), ("figuier", "figuier", "Fig"), ("bambou", "bambou", "Bamboo")]
for d in (DOSSIER, A+"maillages/", A+"models/block/nature/"): os.makedirs(d, exist_ok=True); [os.remove(f) for f in glob.glob(d+"*") if not os.path.basename(f).startswith(("geolier", "boulet", "maillon", "squelette_"))]
for n, a in TEX.items():
    im = Image.fromarray(a := pegase.en_jeu(n, {**titan.HD, **pegase.HD}.get(n, a))); im = im if (a[..., 3] < 255).any() else im.convert("RGB"); im.quantize(255, method=Image.Quantize.FASTOCTREE).save(DOSSIER+n+".png", optimize=True) if 0 else im.save(DOSSIER+n+".png", optimize=True)
for n, (F, d) in ANIM.items(): im = Image.fromarray(np.concatenate(F)); im.save(DOSSIER+n+".png", optimize=True); dump(DOSSIER+n+".png.mcmeta", {"animation": {"frametime": d}})
fr, en, out = {}, {}, []
def objet(n, tex, f, e): dump(A+f"models/item/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": TX+tex}}); fr["block.onepiecemod."+n], en["block.onepiecemod."+n] = f, e; dump(RES+f"data/onepiecemod/loot_table/blocks/{n}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": ID+n}], "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
for i, (n, f, e) in enumerate(ESSENCES, 1):
    t = "canne" if n == "bambou" else "ecorce_"+n; b = "branche_"+n; dump(A+f"models/block/nature/{b}.json", {"loader": ID+"branche", "essence": i, "textures": {"bois": TX+t, "particle": TX+t}}); dump(A+f"blockstates/{b}.json", {"variants": {"": {"model": ID+"block/nature/"+b}}}); objet(b, t, "Branche de "+f if n[0] not in "eo" else "Branche d'"+f, e+" Branch"); out.append(dict(name=b, genre="branche"))
dump(A+"blockstates/tronc_corps.json", {"variants": {"": {"model": "minecraft:block/air"}}}); out.append(dict(name="tronc_corps", genre="corps")); fr["block.onepiecemod.tronc_corps"], en["block.onepiecemod.tronc_corps"] = "Cœur de tronc", "Trunk Core"
dump(A+"blockstates/ecume.json", {"variants": {"": {"model": ID+"block/nature/ecume"}}}); dump(A+"models/block/nature/ecume.json", {"parent": "minecraft:block/block", "loader": ID+"ecume", "textures": {"all": TX+"ecume", "particle": TX+"ecume"}}); out.append(dict(name="ecume", genre="ecume")); fr["block.onepiecemod.ecume"], en["block.onepiecemod.ecume"] = "Écume", "Sea Foam"
FLEUR = {"azalee_ely": "fl_petale_rose", "azalee_pale": "fl_petale_pale", "camelia": "fl_petale_rouge", "laurier_rose": "fl_petale_pale", "marguerites_ely": "fl_petale_blanc", "boutons_or": "fl_petale_jaune", "coquelicots": "fl_coquelicot", "lys_ely": "fl_lys", "genet_ely": "fl_petale_jaune", "thym": "fl_petale_mauve", "campanules": "fl_glycine", "oeillets": "fl_oeillet", "lavande_ely": "epi_lavande", "lavande_jeune": "epi_lavande", "graminee": "epi_dore", "plumet_dune": "plumet", "petales_ely": "fl_petale_pale", "lotus_ely": "petale_lotus", "lotus_bouton": "petale_lotus", "glycine_mur": "fl_glycine", "glycine_libre": "fl_glycine", "joubarbe": "sedum"}
BAS = lambda p: p["genre"] in ("herbe", "plat", "pierre")   # ces plantes savent aussi se poser sur une dalle, un demi-bloc plus bas
for n, p in P.items():
    ms = []
    for i, f in enumerate(p["formes"]):
        m = f"{n}_{i}"; open(A+f"maillages/{m}.bin", "wb").write(f.octets()); t = f.textures(); cut = any((TEX[q][..., 3] < 255).any() for q in t)
        dump(A+f"models/block/nature/{m}.json", {"loader": ID+"maille", "maille": m, "render_type": ("minecraft:cutout" if p["genre"] == "sculpt" else "minecraft:cutout_mipped") if cut else "minecraft:solid", "textures": {**{f"t{k}": TX+q for k, q in enumerate(t)}, "particle": TX+t[0]}}); ms.append(ID+"block/nature/"+m)
        if BAS(p): j = json.load(open(A+f"models/block/nature/{m}.json")); dump(A+f"models/block/nature/{m}_bas.json", {**j, "bas": True})
    if p["genre"] in ("feu", "coffre", "rite", "vent"):   # deux etats : mort ou rallume, ferme ou ouvert (tools/aventure.py)
        k_ = "open" if p["genre"] == "coffre" else "lit"; dump(A+f"blockstates/{n}.json", {"variants": {f"facing={f},{k_}={str(bool(i)).lower()}": {"model": ms[i], **({"y": y} if y else {})} for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)) for i in (0, 1)}})
        objet(n, p["icone"], p["fr"], p["en"]); out.append(dict(name=n, genre=p["genre"], boite=p["boite"], lum=p["lum"])); continue
    dump(A+f"blockstates/{n}.json", {"variants": {f"facing={f}": [{"model": m, **({"y": y} if y else {})} for m in ms] for f, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270))} if p["genre"] in ("mur", "sculpt") else {f"bas={str(b).lower()}": [{"model": m+"_bas"*b, **({"y": y} if y else {})} for m in ms for y in (0, 90, 180, 270)] for b in (False, True)} if BAS(p) else {"": [{"model": m, **({"y": y} if y else {})} for m in ms for y in (0, 90, 180, 270)]}})
    if p["genre"] == "sculpt":
        tete = n == p["sculpture"]; fr["block.onepiecemod."+n], en["block.onepiecemod."+n] = p["fr"], p["en"]; tete and objet(n, p["icone"], p["fr"], p["en"]); out.append(dict(name=n, genre="sculpt", boite=p["boite"], lum=p["lum"], sculpture=p["sculpture"], case=p["case"], **({"scelle": True} if p.get("scelle") else {}), **({"cases": [list(q) for q in SCULPTURES[n]]} if tete else {}))); continue
    objet(n, FLEUR.get(n, p["formes"][0].textures()[0]), p["fr"], p["en"]); o = dict(name=n, genre=p["genre"], boite=p.get("boite", [2, 0, 2, 14, 12, 14]))
    if p["genre"] == "mur": o["boite"] = [[1, 0, 11, 15, 16, 16]]
    if n in ("petales_ely", "feuilles_mortes", "tapis_mousse", "cailloux_ely", "rameau_mort") or p["genre"] in ("eau", "plat"): o["boite"] = [0, 0, 0, 16, 1 if p["genre"] == "plat" else 1.5, 16]; o["genre"] = "tapis"
    o["bas"] = BAS(p)
    if "teintes" in p: o["teintes"] = [list(c) for c in p["teintes"]]; o["grain"] = p["grain"]
    out.append(o)
# ------------------------------------------------------------------ les arbres sculptes
import io, struct, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from arbres_poses import AGES, MODELES, TEINTES, NOMS, TRONC2
from sculpte import NUANCE, NIV
b = io.BytesIO(); b.write(struct.pack(">i", len(MODELES))); total = 0
for n, m in MODELES.items():
    b.write(struct.pack(">H", len(n))+n.encode()+struct.pack(">i", len(m.cases))); f, e = next((f, e) for k, (f, e) in NOMS.items() if n.startswith(k))
    g = AGES.get(n.partition("_")[2], ("vestige", "Ruin")); q = "sign.onepiecemod.arbre_"+n; fr[q+".1"], en[q+".1"], fr[q+".2"], en[q+".2"] = f, e, *g   # les panneaux de la pepiniere
    for i in range(len(m.cases)): b.write(bytes(m.boite[i])+bytes([m.dur[i]])+struct.pack(">H", len(m.octets[i])//3)+m.octets[i])
    for k in range(m.blocs):
        c = "arbre_"+n+(f"_{k}" if k else ""); nb = min(256, len(m.cases)-256*k); ids = states = 16*(max(1, (nb-1)//16)+1)*m.tours; total += states
        dump(A+f"models/block/nature/{c}.json", {"loader": ID+"arbre", "nuance": NUANCE[m.tf], "tons": NIV, "textures": {"m0": TX+m.tb, "m1": TX+m.tf, "m2": TX+"mousse", "m3": TX+TRONC2(n), "particle": TX+m.tb}}); dump(A+f"blockstates/{c}.json", {"variants": {"": {"model": ID+"block/nature/"+c}}}); fr["block.onepiecemod."+c], en["block.onepiecemod."+c] = f, e
        out.append(dict(name=c, genre="arbre", arbre=n, debut=256*k, nombre=nb, tours=m.tours, bruit=n[:3] == "cer", pierre=n[:4] in ("dieu", "rui_"), eau=n[:4] == "rui_", teintes=[list(q) for q in TEINTES[m.tf][0]], grain=TEINTES[m.tf][1]))
open(RES+"onepiece_arbres.bin.lz", "wb").write(__import__("serre").serre(b.getvalue())); print(len(MODELES), "arbres,", total, "etats,", os.path.getsize(RES+"onepiece_arbres.bin.lz")//1000, "Ko")
dump(RES+"onepiece_nature.json", out)
for l, d in (("fr_fr", fr), ("en_us", en)):
    p = A+f"lang/{l}.json"; s = open(p, encoding="utf-8").read().rstrip(); old = json.loads(s); new = {k: v for k, v in d.items() if k not in old}
    if new: s = s[:-1].rstrip()+",\n"+",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in new.items())+"\n}\n"; json.loads(s); open(p, "w", encoding="utf-8").write(s)
print(len(out), "blocs de nature ;", round(sum(os.path.getsize(f) for f in glob.glob(A+"maillages/*"))/1e6, 2), "Mo de maillages")
print("gardien :", gardien.ecrire(A+"maillages"), "facettes"); print("sibylle :", sibylle.ecrire(A+"maillages"), "facettes")
print("colosse :", titan.ecrire(A+"maillages"), "facettes")
print("pegase :", pegase.ecrire(A+"maillages"), "facettes")
