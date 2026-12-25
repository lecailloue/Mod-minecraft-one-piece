"""Les memes creatures, d'une autre matiere : la meute d'energie verte (le predateur), la nuee de feu (le pterosaure) ; et les fissures de la meteorite, orange au lieu de vertes.
Usage : python3 tools/dinospectres.py (depuis la racine, apres tools/voxel/fabrique.py)"""
import numpy as np
from PIL import Image
D = "src/main/resources/assets/onepiecemod/textures/entity/"
def teinte(source, sortie, tons, force, garde=None, clarte=np.max):
    """la clarte de chaque pixel choisit sa couleur dans "tons", du plus sombre au plus clair"""
    a = np.array(Image.open(D+"zoan_"+source+".png").convert("RGBA")).astype(float); c = np.array([[int(t[i:i+2], 16) for i in (0, 2, 4)] for t in tons.split()], float); g = np.clip(clarte(a[..., :3], -1)/255*force, 0, 1)*(len(c)-1); i = np.minimum(g.astype(int), len(c)-2); f = (g-i)[..., None]
    out = a.copy(); out[..., :3] = c[i]*(1-f)+c[i+1]*f
    if garde is not None: m = garde(a); out[m] = a[m]
    Image.fromarray(out.astype(np.uint8)).save(D+sortie+".png")
teinte("jurassic_beast", "jura_pack", "125420 2e962c 62d646 b0fa78 f0ffd6", 1.25)
teinte("pterosaur", "ptero_flock", "601404 b02e06 ec6010 ffa030 ffe896", 1.5)
# seules les parties vertes changent : la poussiere reste de la poussiere
teinte("jura_quake", "jura_crash", "2a0802 8a2806 d05010 ff8c26 ffb84c ffe8a4 fff6dc", 1., lambda a: a[..., 1] <= a[..., 0]*1.03, np.mean)
