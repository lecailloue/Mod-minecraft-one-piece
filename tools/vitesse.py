"""Le panneau de vitesse des bateaux, tire de l'image du createur du mod : textures/gui/vitesse/<echelle>.png (lu par client/SpeedSign).

Usage : python3 tools/vitesse.py <image.png>
On enleve le nombre et l'on eteint les treize cases. Il mesure 48 x 20 au-dessus de la barre de vie : une image par echelle d'interface, a la taille exacte
ou elle s'affiche, pour que rien ne soit flou. Dessous se rangent la bande des cases allumees, la meme en or (celles d'un bateau ameliore, au-dela de
vingt-cinq noeuds), puis les signes "0123456789.-kn" avec leur ombre : le jeu en compose le vrai nombre.
"""
import math, sys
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
def gold(on, off):
    """Les cases allumees, de l'orange au jaune d'or ; le bois et les cadres ne changent pas."""
    on, off = on.astype(float), off.astype(float); k = np.clip(np.abs(on[..., :3]-off[..., :3]).max(-1, keepdims=True)/60-.15, 0, 1); x = np.linspace(0, 1, on.shape[1])[None, :, None]
    warm = np.array((255, 128, 24.))*(1-x)+np.array((255, 226, 84.))*x; light = on[..., :3].max(-1, keepdims=True)/235; out = on.copy(); out[..., :3] = on[..., :3]*(1-k)+np.clip(warm*light, 0, 255)*k; return out.round().astype(np.uint8)
WIDE, HIGH = 48, 20  # en pixels d'interface, comme dans SpeedSign
SIGNS = {
    "0": (".####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."), "1": ("..##..", "####..", "..##..", "..##..", "..##..", "..##..", "..##..", "######"),
    "2": (".####.", "##..##", "....##", "....##", "..###.", ".##...", "##..##", "######"), "3": (".####.", "##..##", "....##", "..###.", "....##", "....##", "##..##", ".####."),
    "4": ("...###", "..####", ".##.##", "##..##", "######", "....##", "....##", "...###"), "5": ("######", "##....", "#####.", "....##", "....##", "##..##", "##..##", ".####."),
    "6": (".####.", "##..##", "##....", "#####.", "##..##", "##..##", "##..##", ".####."), "7": ("######", "##..##", "....##", "...##.", "...##.", "..##..", "..##..", "..##.."),
    "8": (".####.", "##..##", "##..##", ".####.", "##..##", "##..##", "##..##", ".####."), "9": (".####.", "##..##", "##..##", "##..##", ".#####", "....##", "##..##", ".####."),
    ".": ("..", "..", "..", "..", "..", "..", "##", "##"), "-": ("....", "....", "....", "####", "####", "....", "....", "...."),
    "k": ("###....", ".##....", ".##.###", ".##.##.", ".####..", ".##.##.", ".##..##", "####.##"), "n": ("........", "........", "####.##.", ".######.", ".##..##.", ".##..##.", ".##..##.", "####.###")}
def signs(s, wide):
    """Les signes a cette echelle : une case de leur dessin vaut un demi-pixel d'interface."""
    K = 24; row = np.zeros((math.ceil(4.25*s)+1, wide, 4), np.uint8); x = 0
    for rows in SIGNS.values():
        w, h = math.ceil(len(rows[0])*s/2), row.shape[0]; big = np.zeros((h*K, w*K, 4)); c = s*K//2
        for color, drop in (((23, 12, 6), c//2), ((253, 235, 198), 0)):
            for j, line in enumerate(rows):
                for i, k in enumerate(line):
                    if k == "#": big[j*c+drop:(j+1)*c+drop, i*c:(i+1)*c] = color+(255,)
        a = big[..., 3:]/255; f = lambda v: v.reshape(h, K, w, K, -1).mean((1, 3)); al = f(a); row[:, x:x+w] = np.dstack([f(big[..., :3]*a)/np.maximum(al, 1e-6), al*255]).round(); x += w+1
    return row
size = lambda img, s: np.array(Image.fromarray(img[Y0:Y0+H, X0:X0+W].astype(np.uint8), "RGBA").resize((WIDE*s, HIGH*s), Image.LANCZOS))
for s in range(1, 7):
    base, lit = size(a, s), size(on, s); h, wide = HIGH*s, WIDE*s+16; r0, r1 = math.floor(386/606*h), math.ceil(458/606*h); pad = lambda v: np.pad(v, ((0, 0), (0, wide-v.shape[1]), (0, 0)))
    out = np.concatenate([pad(base), pad(lit[r0:r1]), pad(gold(lit[r0:r1], base[r0:r1])), signs(s, wide)])
    name = f"src/main/resources/assets/onepiecemod/textures/gui/vitesse/{s}.png"; Image.fromarray(out, "RGBA").save(name, optimize=True); open(name+".mcmeta", "w").write('{"texture": {"blur": true, "clamp": true}}\n')
