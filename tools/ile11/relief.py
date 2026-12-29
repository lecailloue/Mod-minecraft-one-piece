"""Le relief d'Elyshimasi (ile 1.1), au pas d'un bloc. Repere de l'ile : le milieu est (0, 0), le nord est -z.
Reglages en tete ; tout est tire de bruits fixes : l'ile est la meme dans tous les mondes."""
import os, sys
os.environ.setdefault("ILE_NY", "200"); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ile0")); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from scipy import ndimage as nd
from moteur import *
from nature import noise, fbm, smooth, mix, hsh
MER = 63                      # les colonnes d'eau de la mer vont jusqu'a y = 62
RAYON = 1.0                   # agrandit ou retrecit le contour
SOMMET = 226                  # le pic enneige
a_ = np.arange(N, dtype=float); X, Z = np.meshgrid(a_+X0, a_+Z0, indexing="ij"); rnd = np.random.default_rng(1101).random((N, N))
gauss = lambda x, z, rx, rz=None, t=0.: np.exp(-(((X-x)*np.cos(t)+(Z-z)*np.sin(t))/rx)**2-((-(X-x)*np.sin(t)+(Z-z)*np.cos(t))/(rz or rx))**2)
def I(x, z): return int(round(x))-X0, int(round(z))-Z0
# ------------------------------------------------------------------ 1. le contour
E = 1-np.hypot(X/(770*RAYON), Z/(720*RAYON))+.15*fbm(X, Z, 300, 1101)+.075*noise(X/74, Z/74, 1102)+.045*(1-2*np.abs(noise(X/52, Z/52, 1107)))+.026*noise(X/24, Z/24, 1103)+.012*noise(X/10, Z/10, 1104)
BAIES = [(-350, 640, 150, .55), (400, 610, 95, .42), (770, 30, 150, .5), (-560, -400, 95, .4), (-790, 90, 120, .42), (90, -700, 80, .4), (75, 690, 60, .34)]   # plages et criques
CAPS = [(-130, 660, 70, .22), (240, 640, 80, .22), (640, -250, 90, .2), (690, 260, 90, .22), (-620, 330, 90, .18)]
for x, z, r, k in BAIES: E -= k*gauss(x, z, r)
for x, z, r, k in CAPS: E += k*gauss(x, z, r)
terre = E > 0; lab, n = nd.label(terre); terre = lab == lab[N//2, N//2]; terre = nd.binary_fill_holes(terre)
S = (nd.distance_transform_edt(terre)-nd.distance_transform_edt(~terre)).astype(np.float32)   # distance au rivage, positive a terre
plage = np.zeros((N, N))                                                                       # 1 : plage de sable, 0 : falaise
for x, z, r, k in BAIES: plage = np.maximum(plage, smooth((gauss(x, z, r*1.12)-.2)/.2))
plage = np.maximum(plage, smooth((noise(X/170, Z/170, 1110)-.62)/.1)); galets = noise(X/140, Z/140, 1111) > .25
# ------------------------------------------------------------------ 2. le dedans
arete = 1-np.abs(noise(X/120, Z/120, 1120)); fin = 1-np.abs(noise(X/46, Z/46, 1121))
F = 71+13*smooth(S/210)+8*fbm(X, Z, 170, 1122)*smooth(S/60)+3.2*fbm(X, Z, 48, 1123)*smooth(S/40)
massif = gauss(10, -385, 330, 150)+.55*gauss(-270, -330, 150, 120)+.55*gauss(310, -360, 150, 110)+.3*gauss(-520, -190, 110, 90); F += 78*massif*(.28+.5*arete**1.6+.3*fin*arete)
F += (SOMMET-150)*np.clip(1-np.hypot((X-20)/150, (Z+425)/120), 0, 1)**1.15*(.72+.36*arete); F += 40*gauss(-190, -440, 60, 45)*(.5+.6*fin)+44*gauss(225, -430, 60, 50)*(.5+.6*fin)
F += 34*gauss(-430, -130, 95, 80)*(.5+.55*arete)+38*gauss(420, -230, 100, 75)*(.5+.55*arete)+26*gauss(-250, 230, 80, 60)*(.4+.6*arete)+24*gauss(330, 330, 100, 70)*(.4+.6*arete)+22*gauss(150, 130, 60, 50)*arete
CITE = (520, 40)
val = np.exp(-((X-60*np.sin(Z/150))/(48+.06*np.maximum(0, Z+200)))**2)*smooth((Z+250)/80); F -= 13*val*smooth(S/80)
vallon = np.abs(fbm(X, Z, 210, 1124)); F -= 11*smooth((.13-vallon)/.13)*smooth(S/90)*(1-smooth((dc0-.2)/.6)) if 0 else 11*smooth((.13-vallon)/.13)*smooth(S/90)
butte = smooth((fbm(X, Z, 120, 1125)-.2)/.16)*smooth(S/90)*(1-smooth(massif/.35)); F += butte*(13+7*arete); F = np.maximum(F, 66+2*smooth(S/30))
# des terrasses : le calcaire se casse en bancs
def bancs(F, pas, dur): q = F/pas; b = np.floor(q); f = q-b; return pas*(b+np.clip((f-.5)*dur+.5, 0, 1))
rocheux = smooth((noise(X/105, Z/105, 1130)-.02)/.3)*smooth(S/50); F = mix(F, bancs(F+2*noise(X/27, Z/27, 1131), 11, 3.2), .85*rocheux*smooth((F-76)/12))
# la future cite : de larges terrasses qui descendent vers le port, a l'est
dc = np.hypot((X-CITE[0])/200, (Z-CITE[1])/190)*(1+.12*noise(X/70, Z/70, 1140)); cible = 66+5.*np.clip(np.floor((np.hypot(X-655, (Z-35)*.72)+13*noise(X/46, Z/46, 1141)-34)/25), 0, 12); F = mix(F, np.minimum(cible, 126), smooth((1.12-dc)/.3)*smooth((S-6)/20))
# ------------------------------------------------------------------ 3. la cote
hf = 15+16*smooth((noise(X/130, Z/130, 1150)+.4)/1.1)+3*noise(X/14, Z/14, 1151)          # hauteur des falaises
mont = np.where(plage > .5, 63.2+S*.13+np.maximum(0, S-26)*.42, 0)
bord_f = np.where(S < 3.5, 63.6+(S+1)*2.2+3*noise(X/5, Z/5, 1152), 63+hf*smooth((S-1.5+2.5*noise(X/11, Z/11, 1153))/9)+S*.12)
cote = mix(bord_f, 63.3+S*.12+np.maximum(0, S-24)*.55+1.3*noise(X/19, Z/19, 1154)*smooth(S/14), plage); k = smooth((S-46-24*plage)/46); F = np.where(S > 0, mix(np.minimum(cote, np.maximum(F, cote*0+66)), F, k), F)
m = -S; fond = mix(60-9*smooth(m/9)-.16*m, 62.7-.085*m-.10*np.maximum(0, m-60), plage)+1.6*noise(X/23, Z/23, 1155)*smooth(m/20); recif = 5*np.maximum(0, noise(X/31, Z/31, 1156)-.35)*smooth(m/30)*smooth((140-m)/60); F = np.where(S <= 0, np.minimum(62.6, np.maximum(fond+recif, 22)), F)
# des ilots rocheux au large des caps
rg = np.random.default_rng(77); ILOTS = []
for _ in range(4000):
    if len(ILOTS) >= 34: break
    x, z = rg.uniform(-850, 850, 2); i, j = I(x, z); s = -S[i, j]
    if 16 < s < 78 and plage[i, j] < .35 and all(np.hypot(x-a, z-b) > 34 for a, b, *_ in ILOTS): ILOTS.append((x, z, rg.uniform(4, 13), rg.uniform(4, 24)))
for x, z, r, h in ILOTS:
    d = np.hypot(X-x, Z-z)/r*(1+.25*noise(X/7, Z/7, int(x))); q = d < 2.2; F[q] = np.maximum(F[q], np.where(d[q] < 1, 63+h*(1-d[q]**2.4), 63-(d[q]-1)*14))
# ------------------------------------------------------------------ 4. l'eau douce : chaque bief est plat, l'eau tombe d'un bief a l'autre
WL = np.zeros((N, N), np.int16); LIT = np.zeros((N, N), bool); CHUTES = []
def cours(pts, w=4.5, prof=3, serre=.5):
    """pts : (x, z, niveau) ; le niveau vaut jusqu'au point suivant, puis l'eau tombe."""
    global F
    P_ = []
    for (x, z, l), (x2, z2, l2) in zip(pts, pts[1:]):  # des mille-feuilles : la petite pente se fait par marches d'un bloc
        n = max(2, int(np.hypot(x2-x, z2-z)//9)); dx, dz = z2-z, x-x2; ln = np.hypot(dx, dz)
        for t in range(n): f = t/n; o = 9*np.sin(np.pi*f)*np.sin(f*7+x)*(1 if n > 3 else 0); P_.append((x+(x2-x)*f+dx/ln*o, z+(z2-z)*f+dz/ln*o, l))
        if l-l2 >= 5: CHUTES.append((x2, z2, l, l2))
    P_.append(pts[-1]); x0, x1 = min(p[0] for p in P_)-60, max(p[0] for p in P_)+60; z0, z1 = min(p[1] for p in P_)-60, max(p[1] for p in P_)+60; s = (slice(max(0, int(x0)-X0), int(x1)-X0), slice(max(0, int(z0)-Z0), int(z1)-Z0)); XX, ZZ = X[s], Z[s]; best = np.full(XX.shape, 1e9); lv = np.zeros(XX.shape)
    for (a, b, l), (c, d, _) in zip(P_, P_[1:]):
        q = max(1e-6, (c-a)**2+(d-b)**2); t = np.clip(((XX-a)*(c-a)+(ZZ-b)*(d-b))/q, 0, 1); e = np.hypot(XX-a-t*(c-a), ZZ-b-t*(d-b)); m = e < best; best[m] = e[m]; lv[m] = l
    lit(s, best+1.6*noise(XX/13, ZZ/13, 1160), lv, w, prof, serre)
def lit(s, best, lv, w, prof, serre):
    serre = serre*(.35+1.5*smooth((noise(X[s]/40, Z[s]/40, 1161)+.1)/.5))
    f = F[s]; ee = np.maximum(0, best-w); f2 = np.minimum(f, lv+1.2+np.maximum(0, ee-1.5)*serre+.05*ee**1.6); f2 = np.where(ee < 5, np.maximum(f2, lv+.9+.2*ee), f2); eau = best <= w; f2 = np.where(eau, np.maximum(lv-prof*np.clip((w-best)/2.2+.3, .3, 1)+.4, 20), f2); touche = (ee < 60) & (S[s] > -30) & ~(~eau & (WL[s] > 0)); f[touche] = f2[touche]; q = eau & (S[s] > -6); WL[s][q] = np.maximum(0, lv[q]); LIT[s] |= touche & (ee < 7)
def lac(x, z, r, l, prof=5, rz=None): s = (slice(int(x-r-70)-X0, int(x+r+70)-X0), slice(int(z-r-70)-Z0, int(z+r+70)-Z0)); d = np.hypot(X[s]-x, (Z[s]-z)*(r/(rz or r)))*(1+.16*noise(X[s]/19, Z[s]/19, int(x+z))); lit(s, d, np.full(d.shape, float(l)), r, prof, .55)
def marche_roc(x, z, r, haut, bas, dx, dz):
    """Une paroi nette sous une grande chute : le haut derriere, le bas devant (vers dx, dz)."""
    global F
    u = (X-x)*dx+(Z-z)*dz; v = np.abs((X-x)*dz-(Z-z)*dx); k = smooth((r-v)/(r*.45))*smooth((r*1.2-np.abs(u))/(r*.5)); F = mix(F, np.where(u < 0, np.maximum(F, haut+2+np.maximum(0, v-7)*.3), np.minimum(F, bas+3+np.maximum(0, v-14)*.5+np.maximum(0, u-16)*.1)), k)
marche_roc(28, -278, 52, 178, 130, 0, 1); marche_roc(-24, 92, 30, 97, 88, 0, 1); marche_roc(-520, -318, 44, 101, 66, -.8, -.6)
lac(28, -304, 17, 178, 4); cours([(28, -304, 178), (28, -277, 178), (28, -268, 130)], 5.5); lac(28, -252, 25, 130, 6)
epaule = np.hypot((X-28)/1.5, Z+345)+9*noise(X/26, Z/26, 1165)+5*noise(X/11, Z/11, 1166); paroi_ = -279-.0045*(X-28)**2+7*noise(X/17, Z/17, 1167)*smooth((np.abs(X-28)-7)/12)   # la montagne porte la grande chute, en arc de cercle
F = np.where((WL == 0) & (Z < paroi_), np.maximum(F, 180.5+4*noise(X/15, Z/15, 1168)*smooth((np.abs(X-28)-14)/10)-.9*np.maximum(0, epaule-66)), F)
cours([(28, -252, 130), (64, -188, 130), (66, -181, 118), (30, -120, 117), (4, -72, 116), (2, -66, 106), (-18, -20, 105), (-28, 6, 104)], 5); lac(-30, 38, 40, 104, 7, 32)
cours([(-30, 60, 104), (-25, 91, 104), (-24, 97, 90), (-8, 150, 89), (26, 196, 88), (30, 203, 78), (62, 268, 77), (44, 330, 76), (40, 337, 70), (24, 400, 69), (42, 470, 68), (56, 520, 66), (66, 560, 64), (72, 590, 62), (76, 640, 62)], 6); lac(-10, 118, 20, 90, 5)
cours([(262, -118, 132), (236, -70, 131), (231, -64, 122), (205, -10, 121), (199, -4, 113), (176, 40, 112), (120, 66, 111), (70, 52, 110), (46, 48, 107), (6, 44, 104)], 3.2, 2); lac(262, -128, 11, 132, 4); lac(178, 46, 13, 112, 4)
cours([(-300, -215, 128), (-345, -250, 127), (-352, -255, 116), (-420, -285, 115), (-470, -300, 108), (-516, -315, 102), (-527, -322, 62), (-548, -343, 62)], 3.6, 2); lac(-300, -212, 13, 128, 4); lac(-534, -328, 12, 62, 4)
cours([(-300, 60, 101), (-352, 110, 100), (-358, 117, 91), (-420, 190, 90), (-427, 197, 81), (-430, 300, 79), (-425, 307, 71), (-402, 400, 70), (-394, 425, 67), (-386, 450, 65), (-380, 470, 63), (-375, 488, 62), (-366, 540, 62)], 3, 2); lac(-300, 52, 15, 101, 4)
WL[(WL <= MER) & (S < 8)] = 0; F0_ = F.copy()
# ------------------------------------------------------------------ 5. les falaises en colonnes, puis le sol entier
cell = 3.4; gx, gz = np.floor(X/cell), np.floor(Z/cell); best = np.full((N, N), 1e9, np.float32); CI = np.zeros((N, N), np.int32); CK = np.zeros((N, N), np.int32)
for a in (-1, 0, 1):
    for b in (-1, 0, 1):
        i, k = gx+a, gz+b; px, pz = (i+.15+.7*hsh(i, k, 1170))*cell, (k+.15+.7*hsh(i, k, 1171))*cell; d = np.hypot(X-px, Z-pz); m = d < best; best[m] = d[m]; CI[m] = np.clip(np.rint(px[m]).astype(int)-X0, 0, N-1); CK[m] = np.clip(np.rint(pz[m]).astype(int)-Z0, 0, N-1)
gr = np.hypot(*np.gradient(nd.gaussian_filter(F, 1.2))); raide = nd.maximum_filter(gr, 5) > np.where(LIT, 2.2, 1.0); col_ = F[CI, CK]+3.2*(hsh(CI.astype(float), CK.astype(float), 1172)-.5)*np.clip(gr, .6, 2.2); ici = raide & (WL == 0) & (WL[CI, CK] == 0) & (S > -14) & ~((S < 2) & (col_ < 63)); F = np.where(ici, col_, F)
# l'eau reste dans son lit : aucune berge plus basse qu'elle
v8 = nd.maximum_filter(WL, 3); berge = (WL == 0) & (v8 > 0); F = np.where(berge, np.maximum(F, v8+.6), F)
DENS = F.copy(); H[:] = (np.ceil(F)-1).astype(np.int16); H[berge] = np.maximum(H[berge], v8[berge])
del best, col_
if __name__ == "__main__":
    print("terre", round(float((S > 0).mean()*N*N/1e6), 2), "M blocs, sommet", H.max(), "chutes", len(CHUTES), "ilots", len(ILOTS)); from PIL import Image
    im = np.zeros((N, N, 3)); h = H.astype(float); im[...] = (30, 80, 150); w = h < 63; im[w] = np.stack([20+(h[w]-20)*1.6, 80+(h[w]-20)*2.6, 150+(h[w]-20)*1.2], 1); g = ~w; im[g] = np.stack([70+(h[g]-63)*1.0, 130+(h[g]-63)*.6, 60+(h[g]-63)*1.0], 1); im[g & (S < 24) & (plage > .5)] = (236, 214, 160); im[ici & g] = (190, 184, 178); im[WL > 0] = (60, 150, 230)
    sh = np.clip(1+.12*(np.roll(h, -1, 0)-h+np.roll(h, -1, 1)-h), .55, 1.35); im *= sh[..., None]
    for v in range(-800, 801, 200): im[v-X0, :] *= .85; im[:, v-Z0] *= .85
    Image.fromarray(im.clip(0, 255).astype(np.uint8).transpose(1, 0, 2)).resize((1150, 1150)).save("/tmp/ile/e_carte.png")
