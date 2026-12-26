"""Un lambeau de la brume du Corbeau : une tache pale et douce, aux bords dechires, en gros pixels. Usage : python3 -I tools/brume.py"""
import numpy as np
from PIL import Image
N = 48; rng = np.random.default_rng(7); y, x = np.mgrid[0:N, 0:N]; noise = np.zeros((N, N)); power = 0
for cells, weight in ((3, 1), (6, .6), (12, .35)):  # un bruit doux, a trois echelles
    g = rng.random((cells+2, cells+2)); fx, fy = x/N*cells, y/N*cells; ix, iy = fx.astype(int), fy.astype(int); sx, sy = fx-ix, fy-iy; sx, sy = sx*sx*(3-2*sx), sy*sy*(3-2*sy)
    noise += weight*((g[iy, ix]*(1-sx)+g[iy, ix+1]*sx)*(1-sy)+(g[iy+1, ix]*(1-sx)+g[iy+1, ix+1]*sx)*sy); power += weight
r = np.hypot((x+.5)/N*2-1, ((y+.5)/N*2-1)*1.15); a = np.clip(1.15-r*1.25, 0, 1)**1.2*(.35+1.0*noise/power); a = np.clip(a, 0, 1)/a.max(); a = np.round(a*14)/14
im = np.zeros((N, N, 4), np.uint8); shade = .9+.1*noise/power
for k, c in enumerate((222, 232, 243)): im[..., k] = c*shade
im[..., 3] = a*255; Image.fromarray(im).save("src/main/resources/assets/onepiecemod/textures/particle/brume.png"); print("couverture", round(float(a.mean()), 2))
