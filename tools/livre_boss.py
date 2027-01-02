"""Le livre des boss : la double page (textures/gui/livre_boss.png, 768 x 480, dessinee pour 384 x 240), son icone et son modele. Les textes sont dans aventure.py, l'ecran dans client/LivreBossScreen.java."""
import numpy as np, json
from scipy import ndimage as nd
from PIL import Image
A = "src/main/resources/assets/onepiecemod/"; W, H = 768, 480; r = np.random.default_rng(88); O = np.zeros((H, W, 4)); yy, xx = np.mgrid[0:H, 0:W].astype(float)
def brou(m): g = r.random((H//m+5, W//m+5)); return nd.zoom(g, m, order=3)[m:m+H, m:m+W]
def px(a, k=2): return np.kron(a[::k, ::k], np.ones((k, k)))[:H, :W]   # un grain de deux points, comme le reste du jeu
def boite(x0, y0, x1, y1, c=0): d = np.maximum(np.maximum(x0+c-xx, xx-(x1-1-c)), 0), np.maximum(np.maximum(y0+c-yy, yy-(y1-1-c)), 0); return (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1) & (np.hypot(*d) <= c+.5)
def teint(m, c, k): O[m, :3] = (np.array(c)*k[..., None])[m]; O[m, 3] = 255
# la reliure : du cuir rouge sombre, use aux bords, et ses coins de laiton
cuir = px(.80+.26*brou(40)+.16*brou(6)+.12*r.random((H, W))); teint(boite(0, 0, W, H, 16), (104, 40, 32), cuir); b = boite(0, 0, W, H, 16) & ~boite(4, 4, W-4, H-4, 14); teint(b, (58, 22, 20), cuir)
m = boite(10, 10, W-10, H-10, 10) & ~boite(13, 13, W-13, H-13, 9); teint(m, (196, 146, 62), cuir)
# la tranche, puis les deux pages
for i in range(5): teint(boite(22-i*2+4, 24, W-22+i*2-4, H-20+i*1.0-4, 4), ((214, 192, 148), (186, 160, 114))[i % 2], px(.94+.1*brou(20)))
P0, P1 = boite(26, 18, W//2, H-26, 5), boite(W//2, 18, W-26, H-26, 5); pages = P0 | P1; k = px(.93+.10*brou(70)+.05*brou(12)+.03*r.random((H, W))); k = k*(1-.0*xx); d = nd.distance_transform_edt(pages); k *= 1-.20*np.exp(-d/9)*(.5+brou(14)); pli = np.abs(xx-W/2); k *= 1-.36*np.exp(-pli/11)-.10*np.exp(-pli/46); k *= 1+.05*np.exp(-((pli-90)/50)**2); teint(pages, (240, 221, 178), px(k))
n = brou(48)*.6+brou(18)*.4
for cx, cy, R in ((120, 420, 34), (660, 70, 26), (705, 400, 40), (330, 60, 20)): q = np.hypot(xx-cx, yy-cy)+18*(n-.5); m = pages & (np.abs(q-R) < 1.6); O[m, :3] *= (.90, .84, .74); m = pages & (q < R); O[m, :3] *= (.975, .955, .92)   # de vieilles taches
m = pages & (px(brou(4)) > .93); O[m, :3] *= (.90, .86, .78)
for cx, cy, a, b in ((0, 0, 1, 1), (W, 0, -1, 1), (0, H, 1, -1), (W, H, -1, -1)):   # les coins de la reliure
    u, v = (xx-cx)*a, (yy-cy)*b; m = boite(0, 0, W, H, 16) & (u+v < 54) & (u >= 0) & (v >= 0); teint(m, (206, 158, 70), px(.80+.34*brou(7))); m2 = m & (u+v > 49); O[m2, :3] *= .62; m2 = m & (np.hypot(u-15, v-15) < 5); O[m2, :3] = (246, 214, 132)
# un filet sous le titre de chaque page, avec son losange
for x0, x1, y in ((50, 358, 76), (410, 718, 62)): m = (np.abs(yy-y) < 1) & (xx > x0) & (xx < x1); O[m, :3] = (150, 102, 52); xm = (x0+x1)/2; m = np.abs(xx-xm)+np.abs(yy-y) < 7; O[m, :3] = (170, 52, 40); m = (np.abs(xx-xm)+np.abs(yy-y) < 9) & ~m; O[m, :3] = (110, 70, 36)
Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(A+"textures/gui/livre_boss_table.png", optimize=True)   # la table n'a pas de gravure
# la gravure ou se tient le boss : un cadre d'encre et d'or, un fond de brume
X0, Y0, X1, Y1 = 50, 96, 358, 362; c = boite(X0-8, Y0-8, X1+8, Y1+8, 4); teint(c, (88, 52, 30), px(.9+.2*brou(8))); m = boite(X0-6, Y0-6, X1+6, Y1+6, 3); teint(m, (204, 156, 72), px(.86+.24*brou(10)+.06*((xx+yy) % 8 < 4))); m = boite(X0-2, Y0-2, X1+2, Y1+2, 2); teint(m, (60, 34, 22), px(.9+.2*brou(8)))
m = boite(X0, Y0, X1, Y1); u, v = (xx-(X0+X1)/2)/(X1-X0)*2, (yy-Y0)/(Y1-Y0); q = np.exp(-(u**2*1.3+((v-.44)*1.9)**2)); f = (.30+.75*q)*(.86+.28*brou(56)); O[m, :3] = np.clip(np.stack((118*f+34, 84*f+22, 56*f+18), -1), 0, 255)[m]; O[m, 3] = 255
s = boite(X0, Y0, X1, Y1) & (v > .84); O[s, :3] *= (.72, .70, .70); m = boite(X0, Y0, X1, Y1) & (np.abs(v-.84) < .006); O[m, :3] *= .6
for sx, sy in ((X0-8, Y0-8), (X1+8, Y0-8), (X0-8, Y1+8), (X1+8, Y1+8)): m = np.abs(xx-sx)+np.abs(yy-sy) < 17; m &= c; teint(m, (226, 182, 92), px(.84+.3*brou(6)))
Image.fromarray(np.clip(O, 0, 255).astype(np.uint8)).save(A+"textures/gui/livre_boss.png", optimize=True)
# ------------------------------------------------------------------ l'icone : un livre rouge, ses coins d'or, un crane couronne dessus
I = ("................", "....kkkkkkkkkk..", "...kgrRRRRRRgk..", "...kRRRyRyyRRk..", "..kdRRyyyyyRRkk.", "..kdRRwwwwwRRkp.", "..kdRRwkwkwRRkp.", "..kdRRwwwwwRRkp.", "..kdRRRwkwRRRkp.", "..kdRRRRRRRRRkp.", "..kdgRRRRRRRgkp.", "..kdkkkkkkkkkkp.", "..kqpqpqpqpqpqk.", "...kqqqqqqqqqqk.", "....kkkkkkkkkk..", "................")
C = dict(k=(44, 18, 18), R=(156, 44, 40), r=(192, 66, 54), d=(104, 30, 30), g=(236, 190, 92), y=(250, 206, 96), w=(238, 228, 204), p=(232, 214, 172), q=(200, 176, 128)); im = np.zeros((16, 16, 4), np.uint8); [im.__setitem__((y, x), (*C[c], 255)) for y, l in enumerate(I) for x, c in enumerate(l) if c != "."]; Image.fromarray(im).save(A+"textures/item/livre_boss.png")
json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "onepiecemod:item/livre_boss"}}, open(A+"models/item/livre_boss.json", "w"))
