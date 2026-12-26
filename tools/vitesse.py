"""Le panneau de vitesse des bateaux, tire de l'image du createur du mod : textures/gui/vitesse/<echelle>.png (lu par client/SpeedSign).

Usage : python3 tools/vitesse.py <image.png>
On enleve le nombre et l'on eteint les treize cases : le jeu ecrit le vrai nombre, et recolle par-dessus la bande des cases allumees, du dessous de l'image.
Une image par echelle d'interface, a la taille exacte ou elle s'affiche : ses gros pixels restent nets.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
X0, Y0, W, H = 342, 57, 1488, 606  # le panneau dans l'image
CASE, PAS = 653, 79.2  # la premiere case, et de l'une a l'autre
a = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(int); a[..., 3] = np.where(a[..., 3] < 96, 0, 255)
lab, _ = ndimage.label(a[..., 3] > 0); a[..., 3][lab != np.bincount(lab.ravel())[1:].argmax()+1] = 0; a[a[..., 3] == 0] = 0
wood = a[258:381, 776:808, :3]; pick = np.random.default_rng(1).integers(0, 32, (123, 606))
a[258:381, 812:1418, :3] = ndimage.uniform_filter(np.take_along_axis(wood, pick[..., None].repeat(3, 2), 1).astype(float), (5, 9, 1)).round()
on = a.copy(); off = a[440:520, 1590:1682].copy()
colors = [a[455:505, int(CASE+PAS*i)+20:int(CASE+PAS*i)+50, :3].reshape(-1, 3).mean(0) for i in range(9)]+[np.array(c) for c in ((22, 230, 204), (42, 238, 192), (72, 245, 180), (108, 250, 170))]
for i in range(13):
    x = int(round(1590-PAS*(12-i)))
    if i < 9: a[440:520, x:x+92] = off
    else:  # les quatre dernieres n'etaient pas allumees : la neuvieme, dans leur couleur
        ref = on[440:520, int(round(1590-PAS*4)):int(round(1590-PAS*4))+92].astype(float); lit = ref[..., 1] > 120; ref[lit, :3] = np.clip(ref[lit, :3]*(colors[i]/colors[8]), 0, 255); on[440:520, x:x+92] = ref.round()
size = lambda img, s: np.array(Image.fromarray(img[Y0:Y0+H, X0:X0+W].astype(np.uint8), "RGBA").resize((128*s, 52*s), Image.LANCZOS))
for s in (1, 2, 3, 4, 6):
    base, lit = size(a, s), size(on, s); r0, r1 = int(np.floor(386/606*52*s)), int(np.ceil(458/606*52*s)); out = np.concatenate([base, lit[r0:r1]])
    name = f"src/main/resources/assets/onepiecemod/textures/gui/vitesse/{s}.png"; img = Image.fromarray(out, "RGBA")
    if s > 1: img = img.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    img.save(name, optimize=True); open(name+".mcmeta", "w").write('{"texture": {"blur": true, "clamp": true}}\n')
