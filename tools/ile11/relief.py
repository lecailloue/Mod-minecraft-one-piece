"""Le relief d'Elyshimasi (ile 1.1), au pas d'un bloc. Repere de l'ile : le milieu est (0, 0), le nord est -z.
Reglages en tete ; tout est tire de bruits fixes : l'ile est la meme dans tous les mondes."""
import os, sys
os.environ.setdefault("ILE_NY", "240"); os.environ.setdefault("ILE_Y0", "0"); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ile0")); sys.path.insert(0, os.path.dirname(__file__))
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
# la cite : le flanc monte du port vers le palais, a l'ouest ; ses esplanades sont imposees plus bas
CITE_M = smooth((1.25-np.hypot((X-530)/210, (Z+5)/280)*(1+.10*noise(X/60, Z/60, 1140)))/.3)*smooth((S-4)/16)
g_ = 66+52*smooth((630-X-18*noise(X/40, Z/40, 1141))/210)+7*noise(X/34, Z/34, 1142)+4*noise(X/15, Z/15, 1146)+60*gauss(456, -96, 66, 52)+26*gauss(470, 72, 60, 46)+20*gauss(560, -190, 60, 46)+14*gauss(585, 170, 60, 46); F = mix(F, np.maximum(66, g_), CITE_M)
# pas de murailles : la pente est bornee, plus ou moins selon l'endroit, puis cassee en gradins
def borne(F, s, n):
    for _ in range(n): F = np.minimum(F, np.minimum.reduce([np.roll(F, d, a) for d in (-1, 1) for a in (0, 1)])+s)
    return F
F = borne(F, 1.0+.75*smooth((noise(X/44, Z/44, 1143)+.35)/.7)+.5*smooth((noise(X/17, Z/17, 1144)-.1)/.4), 60)
# x0, z0, x1, z1, y : le quai de l'auberge, la rue, la terrasse des bains, la bibliotheque et son jardin
def falaises(F):
    # des bancs de roche dure, larges ou etroits, qui se rejoignent et se perdent : chaque pente devient corniches et a-pics
    p = smooth((np.hypot(*np.gradient(nd.gaussian_filter(F, 5)))-.32)/.4); n = 7*noise(X/58, Z/58, 1180)+3.2*noise(X/21, Z/21, 1181)+1.6*noise(X/8, Z/8, 1182); return mix(F, bancs(F+n, 13, 3.6)-n*.55, .92*p*smooth((S-4)/10))
F = falaises(F)
ESPL = [(618, -62, 648, -2, 65), (564, -22, 581, 32, 74), (550, -20, 563, 32, 74), (552, -98, 583, -37, 86), (524, 40, 558, 102, 90), (559, 46, 584, 94, 83),
    # le village en gradins au-dessus de la rue, la place haute, le palais et son parterre, l'observatoire, la culee nord du pont
    (537, -16, 549, 36, 83), (524, -16, 536, 36, 92), (511, -16, 523, 36, 101), (498, -16, 510, 36, 110), (474, -4, 497, 34, 118), (482, 40, 507, 100, 124), (430, 38, 481, 102, 132), (422, -74, 448, -46, 140), (477, -49, 491, -37, 118),
    # le port, le temple du nord, la scene du theatre
    (614, 64, 650, 140, 65), (556, -152, 586, -114, 86), (634, 152, 654, 192, 70)]
RONDS = [(612, 24, 17, 66), (634, -128, 17, 67), (624, 172, 13, 70)]
# ------------------------------------------------------------------ 3. la cote
hf = 15+16*smooth((noise(X/130, Z/130, 1150)+.4)/1.1)+3*noise(X/14, Z/14, 1151)          # hauteur des falaises
mont = np.where(plage > .5, 63.2+S*.13+np.maximum(0, S-26)*.42, 0)
bord_f = np.where(S < 3.5, 63.6+(S+1)*2.2+3*noise(X/5, Z/5, 1152), 63+hf*smooth((S-1.5+2.5*noise(X/11, Z/11, 1153))/9)+S*.12)
cote = mix(bord_f, 63.3+S*.12+np.maximum(0, S-24)*.55+1.3*noise(X/19, Z/19, 1154)*smooth(S/14)+.8*noise(X/6.5, Z/6.5, 1157)*smooth(S/6), plage); k = smooth((S-46-24*plage)/46); F = np.where(S > 0, mix(np.minimum(cote, np.maximum(F, cote*0+66)), F, k), F)
m = -S; fond = mix(60-9*smooth(m/9)-.16*m, 62.7-.085*m-.10*np.maximum(0, m-60), plage)+1.6*noise(X/23, Z/23, 1155)*smooth(m/20); recif = 5*np.maximum(0, noise(X/31, Z/31, 1156)-.35)*smooth(m/30)*smooth((140-m)/60); F = np.where(S <= 0, np.minimum(62.6, np.maximum(fond+recif, 22)), F)
# des ilots rocheux au large des caps
rg = np.random.default_rng(77); ILOTS = []
for _ in range(4000):
    if len(ILOTS) >= 34: break
    x, z = rg.uniform(-850, 850, 2); i, j = I(x, z); s = -S[i, j] if 0 <= i < N and 0 <= j < N else 0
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
    P_.append(pts[-1]); x0, x1 = min(p[0] for p in P_)-60, max(p[0] for p in P_)+60; z0, z1 = min(p[1] for p in P_)-60, max(p[1] for p in P_)+60; s = (slice(max(0, int(x0)-X0), max(0, int(x1)-X0)), slice(max(0, int(z0)-Z0), max(0, int(z1)-Z0))); XX, ZZ = X[s], Z[s]; XX, ZZ = XX+1.8*noise(XX/4.5, ZZ/4.5, 1163)+1.2*noise(XX/2.2, ZZ/2.2, 1164), ZZ+1.8*noise(XX/4.5, ZZ/4.5, 1165)+1.2*noise(XX/2.2, ZZ/2.2, 1166); best = np.full(XX.shape, 1e9); lv = np.zeros(XX.shape)
    for (a, b, l), (c, d, _) in zip(P_, P_[1:]):
        q = max(1e-6, (c-a)**2+(d-b)**2); t = np.clip(((XX-a)*(c-a)+(ZZ-b)*(d-b))/q, 0, 1); e = np.hypot(XX-a-t*(c-a), ZZ-b-t*(d-b)); m = e < best; best[m] = e[m]; lv[m] = l
    lit(s, best+2.0*noise(XX/13, ZZ/13, 1160)+1.1*noise(XX/5, ZZ/5, 1162), lv, w, prof, serre)
def lit(s, best, lv, w, prof, serre):
    if not best.size: return
    serre = serre*(.35+1.5*smooth((noise(X[s]/40, Z[s]/40, 1161)+.1)/.5))
    f = F[s]; ee = np.maximum(0, best-w); f2 = np.minimum(f, lv+1.2+np.maximum(0, ee-1.5)*serre+.05*ee**1.6); f2 = np.where(ee < 5, np.maximum(f2, lv+.9+.2*ee), f2); eau = best <= w; f2 = np.where(eau, np.maximum(lv-prof*np.clip((w-best)/2.2+.3, .3, 1)+.4, 20), f2); touche = (ee < 60) & (S[s] > -30) & ~(~eau & (WL[s] > 0)); f[touche] = f2[touche]; q = eau & (S[s] > -6); WL[s][q] = np.maximum(0, lv[q]); LIT[s] |= touche & (ee < 7)
def lac(x, z, r, l, prof=5, rz=None): s = (slice(max(0, int(x-r-70)-X0), max(0, int(x+r+70)-X0)), slice(max(0, int(z-r-70)-Z0), max(0, int(z+r+70)-Z0))); d = np.hypot(X[s]-x, (Z[s]-z)*(r/(rz or r)))*(1+.16*noise(X[s]/19, Z[s]/19, int(x+z))); lit(s, d, np.full(d.shape, float(l)), r, prof, .55)
def marche_roc(x, z, r, haut, bas, dx, dz):
    """Une paroi nette sous une grande chute : le haut derriere, le bas devant (vers dx, dz)."""
    global F
    u = (X-x)*dx+(Z-z)*dz; v = np.abs((X-x)*dz-(Z-z)*dx); k = smooth((r-v)/(r*.45))*smooth((r*1.2-np.abs(u))/(r*.5)); F = mix(F, np.where(u < 0, np.maximum(F, haut+2+np.maximum(0, v-7)*.3), np.minimum(F, bas+3+np.maximum(0, v-14)*.5+np.maximum(0, u-16)*.1)), k)
def epaule():
    # la montagne s'avance jusqu'au bord de la grande chute, en cirque : ses flancs descendent en corniches de chaque cote
    global F
    n = 9*noise(X/33, Z/33, 1185)+5*noise(X/13, Z/13, 1186); bord = -288+.0052*(X-28)**2*(np.abs(X-28) < 60)+(np.abs(X-28) >= 60)*(18.7+.62*(np.abs(X-28)-60)); g = np.minimum(181+.10*np.maximum(0, -300-Z), 200)-1.05*np.maximum(0, np.hypot((X-28)/1.35, (Z+372)/1.1)-66+n); f = 178-1.9*np.maximum(0, Z-bord+.7*n); q = falaises(np.minimum(g, f)); F = np.where((Z < -215) & (nd.maximum_filter(WL, 5) == 0), np.maximum(F, np.where(np.minimum(g, f) > 60, q, 0)), F)
epaule()
marche_roc(-24, 92, 30, 97, 88, 0, 1); marche_roc(-520, -318, 44, 101, 66, -.8, -.6)
lac(28, -304, 17, 178, 4); cours([(28, -304, 178), (28, -292, 178), (28, -289, 163), (28, -281, 163), (28, -278, 147), (28, -270, 147), (28, -267, 130)], 5.5); lac(28, -252, 25, 130, 6)
cours([(28, -252, 130), (64, -188, 130), (66, -181, 118), (30, -120, 117), (4, -72, 116), (2, -66, 106), (-18, -20, 105), (-28, 6, 104)], 5); lac(-30, 38, 40, 104, 7, 32)
cours([(-30, 60, 104), (-25, 91, 104), (-24, 97, 90), (-8, 150, 89), (26, 196, 88), (30, 203, 78), (62, 268, 77), (44, 330, 76), (40, 337, 70), (24, 400, 69), (42, 470, 68), (56, 520, 66), (66, 560, 64), (72, 590, 62), (76, 640, 62)], 6); lac(-10, 118, 20, 90, 5)
cours([(262, -118, 132), (236, -70, 131), (231, -64, 122), (205, -10, 121), (199, -4, 113), (176, 40, 112), (120, 66, 111), (70, 52, 110), (46, 48, 107), (6, 44, 104)], 3.2, 2); lac(262, -128, 11, 132, 4); lac(178, 46, 13, 112, 4)
cours([(-300, -215, 128), (-345, -250, 127), (-352, -255, 116), (-420, -285, 115), (-470, -300, 108), (-516, -315, 102), (-527, -322, 62), (-548, -343, 62)], 3.6, 2); lac(-300, -212, 13, 128, 4); lac(-534, -328, 12, 62, 4)
cours([(-300, 60, 101), (-352, 110, 100), (-358, 117, 91), (-420, 190, 90), (-427, 197, 81), (-430, 300, 79), (-425, 307, 71), (-402, 400, 70), (-394, 425, 67), (-386, 450, 65), (-380, 470, 63), (-375, 488, 62), (-366, 540, 62)], 3, 2); lac(-300, 52, 15, 101, 4)
# la cascade de la cite : trois bassins au-dessus des bains, trois en dessous
cours([(446, -92, 136), (468, -90, 136), (472, -89, 124), (486, -84, 124), (490, -82, 110), (504, -76, 110), (508, -73, 99), (526, -54, 99), (530, -51, 92), (552, -46, 92), (556, -46, 85), (570, -47, 85), (576, -58, 85)], 3.0, 3, 2.4); lac(446, -94, 11, 136, 4); lac(480, -86, 7.5, 124, 3); lac(498, -79, 7, 110, 3); lac(516, -64, 6, 99, 3); lac(541, -48, 4.6, 92, 3)
cours([(588, -68, 78), (601, -76, 78), (605, -81, 71), (619, -83, 71), (623, -84, 65), (636, -86, 65), (640, -86, 62), (720, -92, 62)], 3.4, 3, 1.8); lac(594, -70, 6.5, 78, 3); lac(613, -82, 7, 71, 3); lac(631, -85, 6, 65, 3)
# le ruisseau du village : il nait dans le col, tombe sous le pont aux deux tours et longe les gradins jusqu'a la rue
cours([(446, -10, 116), (467, -15, 116), (470, -17, 100), (497, -23, 100), (501, -24, 91), (516, -26, 91), (520, -26, 82), (536, -27, 82), (540, -27, 73), (555, -28, 73)], 2.8, 3, 2.6); lac(446, -10, 7, 116, 3); lac(484, -20, 6, 100, 3, 5); lac(553, -28, 5, 73, 3, 4)
WL[(WL <= MER) & (S < 8)] = 0; epaule()
def impose(d, y, s=2.1):
    """Une esplanade : le sol a y, les alentours la rejoignent en gradins raides."""
    global F
    e = np.maximum(0, d-1); q = (WL == 0) & (d < 60); lo, hi = y+.9-s*e-.02*e*e, y+.9+s*e+.02*e*e; F = np.where(q, np.clip(F, np.where(S > 2, lo, -99), hi), F)
for x0, z0, x1, z1, y in ESPL: impose(np.hypot(np.maximum(np.maximum(x0-X, X-x1), 0), np.maximum(np.maximum(z0-Z, Z-z1), 0)), y)
for x, z, r_, y in RONDS: impose(np.maximum(0, np.hypot(X-x, Z-z)-r_), y)
pres = nd.maximum_filter(WL, 33) > 0; F = np.where((WL == 0) & (S > 0) & (nd.maximum_filter(WL, 5) == 0), np.minimum(F, borne(F, np.where(pres, 2.3+1.3*noise(X/12, Z/12, 1148), 1.5+1.3*smooth((noise(X/31, Z/31, 1147)+.2)/.6)), 26)), F)
d_eau, ix_ = nd.distance_transform_edt(WL == 0, return_indices=True); F = np.where((WL == 0) & (S > 2) & (d_eau < 70), np.maximum(F, WL[ix_[0], ix_[1]]+.7-(1.2+.7*noise(X/16, Z/16, 1149)+.5*noise(X/5, Z/5, 1159))*np.maximum(0, d_eau-2.5)), F); del ix_   # les lacs perches s'adossent a la pente
for x0, z0, x1, z1, y in ESPL: impose(np.hypot(np.maximum(np.maximum(x0-X, X-x1), 0), np.maximum(np.maximum(z0-Z, Z-z1), 0)), y)
raide_ = smooth((np.hypot(*np.gradient(nd.gaussian_filter(F, 2)))-.75)/.6)*(WL == 0)*smooth((S-3)/6); plats_ = np.zeros((N, N), bool)
for x0, z0, x1, z1, y in ESPL: plats_ |= (X >= x0-2) & (X <= x1+2) & (Z >= z0-2) & (Z <= z1+2)
for x, z, r_, y in RONDS: plats_ |= np.hypot(X-x, Z-z) < r_+2
F = np.where(plats_, F, mix(F, bancs(F+3.5*noise(X/19, Z/19, 1145), 8.5, 1.9)-2.5*noise(X/19, Z/19, 1145), .8*raide_)); F0_ = F.copy()
# ------------------------------------------------------------------ 5. la roche : crevasses, blocs casses, rien de regulier
gr = np.hypot(*np.gradient(nd.gaussian_filter(F, 1.4))); RAIDE = smooth((gr-.7)/.7)*~plats_*(WL == 0)*(S > -3); RAIDE = np.where(nd.maximum_filter(WL, 5) > 0, 0, RAIDE)
crev = 1-np.abs(noise(X/15+.6*noise(X/9, Z/9, 1171), Z/15, 1170)); crev2 = 1-np.abs(noise(X/6.5, Z/6.5, 1172)); blocs = np.where(rnd < .5, 0, 0)+2.4*noise(X/7, Z/7, 1173)+1.5*noise(X/3.1, Z/3.1, 1174)
F = F+RAIDE*(blocs-5.5*smooth((crev-.88)/.12)-2.2*smooth((crev2-.86)/.14)); eb = smooth((gr-.45)/.3)*(1-smooth((gr-.9)/.4))*~plats_*(WL == 0)*(S > 2); F += eb*1.1*np.maximum(0, noise(X/2.6, Z/2.6, 1175))*2   # et des eboulis au pied
ici = RAIDE > .3
# ------------------------------------------------------------------ 6. les plages : un croissant net, une pente douce de sable, un lagon peu profond (sols et decor : plages.py)
# nom : (x, z, rayon, genre, largeur du sable, avancee vers la mer)
PLAGES = {"cite": (664, 28, 62, "cite", 34, 0), "estuaire": (676, -100, 60, "olive", 20, 4), "sud du port": (700, 178, 60, "dunes", 18, 2), "crique blanche": (672, 338, 92, "galets", 15, 5), "baie du sud": (330, 590, 130, "olive", 27, 8),
    "embouchure": (78, 668, 105, "bambou", 24, 6), "baie de l'ouest": (-300, 560, 210, "dunes", 28, 8), "crique des pecheurs": (-690, 55, 130, "olive", 24, 6), "crique de la cascade": (-555, -355, 130, "cascade", 21, 6), "plage du nord": (76, -622, 90, "bambou", 21, 6), "pointe du nord": (-70, -680, 95, "dunes", 20, 5)}
GENRES = ["", "olive", "galets", "dunes", "bambou", "cascade", "cite"]; NOMP = list(PLAGES)
def capsule(x0, z0, x1, z1, r0, r1): q = (x1-x0)**2+(z1-z0)**2; t = np.clip(((X-x0)*(x1-x0)+(Z-z0)*(z1-z0))/q, 0, 1); return r0+(r1-r0)*t-np.hypot(X-x0-t*(x1-x0), Z-z0-t*(z1-z0))
SL = nd.gaussian_filter(S, 7); dmin = np.full((N, N), 9.); QP = np.zeros((N, N), np.int8); LP = np.zeros((N, N), np.float32); av = np.zeros((N, N), np.float32); ZP = np.zeros((N, N), np.float32)
for j, (x, z, r, g, l, a) in enumerate(PLAGES.values(), 1):
    if g == "cite": continue
    d = np.hypot(X-x, Z-z)/r; q = d < dmin; dmin[q] = d[q]; QP[q] = j; LP[q] = l; av[q] = a*(1-smooth((d[q]-.7)/.35)); ZP[q] = 1-smooth((d[q]-.86)/.2)
ZP *= smooth((plage-.25)/.3); SP = SL+av*ZP+.9*noise(X/16, Z/16, 1301)
for x0, z0, x1, z1, w0, w1 in ((74, 628, 80, 690, 4.5, 9), (-376, 478, -372, 522, 3.5, 7), (-529, -324, -556, -376, 8.5, 13), (648, -88, 712, -96, 4, 8)): SP = np.minimum(SP, -capsule(x0, z0, x1, z1, w0, w1)+.8*noise(X/6, Z/6, 1309))   # les rivieres rejoignent la mer a travers le sable
# la plage de la cite : un croissant entre le quai de l'auberge et le port, ferme par une langue de sable et son ilot
croissant = 659+9*((Z-24)/30)**2-X; sc = np.maximum(np.minimum(croissant, 62.5-Z+0*X), np.maximum(capsule(664, 54, 692, 47, 5.5, 4), 10.5-np.hypot(X-697, Z-45)*(1+.10*noise(X/5, Z/5, 1302)))); wc = smooth((Z+3)/2)*smooth((63-Z)/2)*smooth((X-622)/8)*smooth((735-X)/40); j = NOMP.index("cite")+1; q = wc > ZP; QP[q] = j; LP[q] = 34; ZP = np.maximum(ZP, wc); SP = np.where(wc > 0, mix(SP, sc+.7*noise(X/12, Z/12, 1303), smooth(wc*2)), SP)
CHM = capsule(-529, -324, -556, -376, 8.5, 13) > 0; WL[CHM & (WL < 70)] = 0; CHM &= WL == 0; d = np.hypot(X+521, Z+316); LP = np.where(QP == NOMP.index("crique de la cascade")+1, mix(LP, 1.5, smooth((46-d)/26)), LP).astype(np.float32); HCH = 36*smooth((44-d)/20)*(1+.10*noise(X/7, Z/7, 1312))   # la grande chute de l'ouest tombe droit dans le lagon
prot = nd.binary_dilation(plats_, iterations=2) | (WL > 0) | (nd.maximum_filter(WL, 3) > 0) | (F < 62.6) & (S > 3) & (NOMP.index("cite")+1 != QP); ZP[prot & ~CHM] = 0; ZP[CHM] = np.maximum(ZP[CHM], .9)
AP = np.where((S > -4) & (S < 95) & (dmin < 1.05), QP, 0)   # l'arriere-plage : ce qui y pousse depend du genre
GP = np.array([0]+[GENRES.index(v[3]) for v in PLAGES.values()], np.int8)[QP]; ZONE = ZP > .5; NUL = ZONE & (SP < LP-1) & (SP > -3)   # le sable nu : aucun arbre n'y pousse
AP = np.array([0]+[GENRES.index(v[3]) for v in PLAGES.values()], np.int8)[AP]
t = np.maximum(SP, 0); p = np.minimum(t, LP); sab = np.where(QP == NOMP.index("cite")+1, 62.25+.052*p+.0017*p*p, 62.3+.026*p+.0013*p*p); m = np.maximum(0, -SP); mer = 61.98-.060*m-.0011*m*m+(.42*noise(X/7, Z/7, 1313)+.30*noise(X/2.6, Z/2.6, 1314))*smooth((m-4)/8); dune = 1.25*np.maximum(0, noise(X/12, Z/9, 1304)+.15)*smooth((t-11)/8)*(1-smooth((t-LP-10)/14))*np.isin(GP, (1, 3))
fal = np.isin(GP, (GENRES.index("galets"), GENRES.index("cascade"))); u = np.maximum(0, t-LP); paroi = 64.5+np.maximum(19+8*noise(X/37, Z/37, 1305), HCH)*smooth((u-1.5-3.2*noise(X/9, Z/9, 1306))/6)+.10*u+RAIDE*0+1.9*noise(X/6.5, Z/6.5, 1307)*smooth(u/4)+1.3*noise(X/3.1, Z/3.1, 1308)*smooth(u/4)
arr = np.where(fal, mix(np.maximum(F, paroi), F, smooth((u-22)/34)), np.minimum(F, sab+.10*u+.018*u*u)); arr = np.where(GP == GENRES.index("cite"), np.minimum(np.maximum(F, 65), sab+.3*u), arr)
neuf = np.where(SP > 0, np.where(t < LP, sab+dune, np.maximum(arr, sab)), np.minimum(mer, 61.98)); prof_ = smooth((m-62)/30); neuf = mix(neuf, np.minimum(F, neuf), prof_); F = np.where(ZP > .02, mix(F, neuf, smooth(ZP*1.6-.3)), F); bas_ = ZONE & (SP <= 0); F[bas_] = np.minimum(F[bas_], 61.98); q = ZONE & (SP > 0) & (SP < 3); F[q] = np.clip(F[q], 62.05, 63)
d = np.hypot(X-697, Z-45)+1.1*noise(X/4, Z/4, 1310); q = (d < 11) & (wc > 0); F[q] = np.maximum(F[q], (62.4+4.7*smooth((9.6-d)/2.4)+1.2*noise(X/2.6, Z/2.6, 1311)*smooth((d-5.8)/2))[q]); NUL &= ~q; ILOT_ = q
S = np.where(ZONE, SP, S).astype(np.float32); plage = np.where(ZONE, 1., np.where(ZP > .02, plage, np.minimum(plage, .3))); galets = np.where(ZONE, GP == GENRES.index("galets"), galets); RAIDE = np.where(ZONE & (SP < LP), 0, RAIDE)
del SL, dmin, av, croissant, sc, t, p, sab, m, mer, dune, fal, u, paroi, arr, neuf, prof_, wc, bas_, q
# l'eau reste dans son lit : aucune berge plus basse qu'elle
F[CHM] = np.minimum(F[CHM], 60.5); v8 = nd.maximum_filter(WL, 3); berge = (WL == 0) & (v8 > 0) & ~CHM; F = np.where(berge, np.maximum(F, v8+.6), F)
DENS = F.copy(); H[:] = (np.ceil(F)-1).astype(np.int16); H[berge] = np.maximum(H[berge], v8[berge])
# le sol monte par demi-blocs : la ou la hauteur tombe entre deux, une dalle (DEMI) adoucit la marche ; elle est posee a la fin, par vegetation.py
_f = F-np.floor(F); DEMI = (_f > .02) & (_f <= .5) & (WL == 0) & ~berge & ((S > 3) & (H >= 64) | ZONE & (SP > 5) & (H >= 63)) & ~plats_; H[DEMI] -= 1
_l = H+1+.5*DEMI; _m = np.where(ZONE & (S < LP), nd.median_filter(_l, 7), nd.median_filter(_l, 3)); _q = (np.abs(_l-_m) >= .5) & (~ZONE | (np.abs(_l-_m) < 1.6)) & (RAIDE < .12) & (WL == 0) & ~berge & (S > 3) & ((H >= 64) | ZONE & (S > 5)) & ~plats_; _l[_q] = _m[_q]; H[_q] = np.ceil(_l[_q]-.5).astype(np.int16)-1; DEMI[_q] = _l[_q] % 1 > 0   # pas de cube tout seul au milieu d'un pre
if __name__ == "__main__":
    print("terre", round(float((S > 0).mean()*N*N/1e6), 2), "M blocs, sommet", H.max(), "chutes", len(CHUTES), "ilots", len(ILOTS)); from PIL import Image
    im = np.zeros((N, N, 3)); h = H.astype(float); im[...] = (30, 80, 150); w = h < 63; im[w] = np.stack([20+(h[w]-20)*1.6, 80+(h[w]-20)*2.6, 150+(h[w]-20)*1.2], 1); g = ~w; im[g] = np.stack([70+(h[g]-63)*1.0, 130+(h[g]-63)*.6, 60+(h[g]-63)*1.0], 1); im[g & (S < 24) & (plage > .5)] = (236, 214, 160); im[ici & g] = (190, 184, 178); im[WL > 0] = (60, 150, 230)
    sh = np.clip(1+.12*(np.roll(h, -1, 0)-h+np.roll(h, -1, 1)-h), .55, 1.35); im *= sh[..., None]
    for v in range(-800, 801, 200): im[v-X0, :] *= .85; im[:, v-Z0] *= .85
    Image.fromarray(im.clip(0, 255).astype(np.uint8).transpose(1, 0, 2)).resize((1150, 1150)).save("/tmp/ile/e_carte.png")
