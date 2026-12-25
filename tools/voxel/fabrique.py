"""Fabrique les modeles du mod faits en voxels : python3 tools/voxel/fabrique.py [magnet_bull sand_spada volt_ball ...]  (rien : tout)

Ecrit les projets Blockbench dans build/voxel/, puis les convertit pour le mod (zoan/*.json et leurs textures). Il faut numpy, Pillow et gcc.
"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.abspath(os.path.join(ICI, "../..")); SORTIE = os.path.join(RACINE, "build/voxel"); os.makedirs(SORTIE, exist_ok=True); sys.path.insert(0, ICI); os.chdir(SORTIE)
import matieres, export, pieces, gestes, importlib
MODELES = {"magnet_"+n: (f, l, gestes.GESTES["magnet_"+n]) for n, f, l in (("scrap", pieces.ferraille, 512), ("pistols", pieces.pistolets, 1024), ("gibson", pieces.gibson, 1024), ("bull", pieces.taureau, 1024), ("horseshoe", pieces.aimant, 1024), ("crown", pieces.couronne, 512))}
for m in ("sable", "foudre", "arche", "mochi", "cire", "neige", "predateur_gestes", "ames_gestes", "acier", "seismes", "fils", "homies", "tenebres", "flammes", "glaces", "magmas", "lumieres", "spectres", "glisse", "chirurgie", "lunes", "terre", "foret", "ressorts", "coups", "phenix", "jurassique", "sabre"):
    if os.path.exists(os.path.join(ICI, m+".py")): MODELES.update(importlib.import_module(m).MODELES)
def un(nom):
    faire, largeur, geste, *clair = MODELES[nom]; export.go(faire(), nom, largeur, geste(), SORTIE, [10, 5, 1]); q = os.path.join(SORTIE, nom); subprocess.check_call([sys.executable, "-I", "tools/dragonconvert.py", q+".bbmodel", q+".png", q+"_glowmask.png", nom]+[str(c) for c in clair], cwd=RACINE)
if __name__ == "__main__":
    noms = sys.argv[1:] or list(MODELES)
    if len(noms) == 1: un(noms[0])
    else:
        with ThreadPoolExecutor(2) as x: codes = list(x.map(lambda n: subprocess.call([sys.executable, os.path.abspath(__file__) if os.path.isabs(__file__) else os.path.join(ICI, "fabrique.py"), n]), noms))
        sys.exit(max(codes))
