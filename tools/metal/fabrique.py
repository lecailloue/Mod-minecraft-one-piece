"""Fabrique les modeles de metal de Kidd : python3 tools/metal/fabrique.py [scrap pistols gibson bull horseshoe crown]

Ecrit les projets Blockbench dans build/metal/, puis les convertit pour le mod (zoan/magnet_*.json et leurs textures). Il faut numpy, Pillow et gcc.
"""
import os, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.abspath(os.path.join(ICI, "../..")); SORTIE = os.path.join(RACINE, "build/metal"); os.makedirs(SORTIE, exist_ok=True); sys.path.insert(0, ICI); os.chdir(SORTIE)
import pieces, gestes, export
MODELES = dict(scrap=(pieces.ferraille, 512), pistols=(pieces.pistolets, 1024), gibson=(pieces.gibson, 1024), bull=(pieces.taureau, 1024), horseshoe=(pieces.aimant, 1024), crown=(pieces.couronne, 512))
for n in sys.argv[1:] or MODELES:
    faire, largeur = MODELES[n]; nom = "magnet_"+n; export.go(faire(), nom, largeur, gestes.GESTES[nom](), SORTIE, [10, 5, 1]); q = os.path.join(SORTIE, nom)
    subprocess.check_call([sys.executable, "-I", "tools/dragonconvert.py", q+".bbmodel", q+".png", q+"_glowmask.png", nom], cwd=RACINE)
