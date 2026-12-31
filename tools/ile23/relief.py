"""Le relief de l'ile d'automne (2.3), au pas d'un bloc. Repere de l'ile : le milieu est (0, 0), le nord est -z.
Comme sur les images : des collines douces, partout des cubes de roche grise en gradins, une montagne de colonnes, une grande chute a etages, un lac a ilots, des falaises en escalier dans la mer.
Le resultat est garde dans /tmp/ile/r23.npz tant que ce fichier ne change pas."""
import os, sys, hashlib
os.environ.setdefault("ILE_NY", "216"); os.environ.setdefault("ILE_Y0", "0"); os.environ.setdefault("ILE_FEN", "-640 -640 1280"); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ile0")); sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from scipy import ndimage as nd
from moteur import *
from nature import noise, fbm, smooth, mix, hsh
MER = 63; a_ = np.arange(N, dtype=np.float32); X, Z = np.meshgrid(a_+X0, a_+Z0, indexing="ij"); rnd = np.random.default_rng(2301).random((N, N)).astype(np.float32)
gauss = lambda x, z, rx, rz=None, t=0.: np.exp(-(((X-x)*np.cos(t)+(Z-z)*np.sin(t))/rx)**2-((-(X-x)*np.sin(t)+(Z-z)*np.cos(t))/(rz or rx))**2)
def I(x, z): return int(round(x))-X0, int(round(z))-Z0
# ------------------------------------------------------------------ les lieux : milieu, demi-largeurs, hauteur du sol (None : celle du terrain)
FORT = [(-104, 126), (104, 126), (118, 30), (74, -92), (-74, -92), (-118, 30)]; YF = 80; YD = 94   # la ville forte ; YD : la terrasse du donjon
DONJON = (-52, -84, 52, -26)
LIEUX = {"mine": (-88, -322, 24, 24, None), "chasse": (66, -300, 20, 17, None), "chateau": (336, -338, 52, 50, 98), "mine_or": (-396, -320, 24, 13, 91), "prison": (-316, -102, 12, 9, 81), "arbre": (444, -132, 30, 30, 87), "moulin": (330, -78, 15, 15, None), "ferme": (352, 28, 30, 26, None), "ecuries": (246, 118, 23, 19, None), "vigne": (384, 172, 27, 22, None),
    "scierie": (-188, 116, 20, 17, 71), "auberge": (212, 254, 17, 22, 70), "hameau": (92, -176, 27, 24, None), "vigie": (-436, 158, 11, 11, None), "camp": (-372, 30, 26, 24, None), "moulin_eau": (170, -86, 13, 14, 86), "phare": (366, 402, 19, 17, None), "capitaine": (-296, 392, 30, 25, None),
    "bourg": (-28, 262, 34, 26, None), "bucherons": (-330, 238, 25, 21, None), "chantier": (-122, 404, 26, 22, 65), "port": (6, 397, 74, 16, 65), "port_haut": (8, 362, 62, 15, 71), "pecheurs": (210, 396, 30, 14, 67), "pecheurs_haut": (214, 368, 30, 12, 74)}
PONT = (-152, 226, 34, 11, 78)   # le pont fort : milieu, demi-longueur (est-ouest), demi-largeur, tablier
def calcul():
    g = {}
    # ---- 1. le contour
    E = 1-np.hypot(X/556, Z/520)+.13*fbm(X, Z, 260, 2301)+.07*noise(X/66, Z/66, 2302)+.05*(1-2*np.abs(noise(X/47, Z/47, 2307)))+.024*noise(X/21, Z/21, 2303)+.012*noise(X/9, Z/9, 2304)
    BAIES = [(0, 545, 165, .62), (500, 92, 105, .5), (70, -545, 92, .5), (-440, 330, 80, .42), (-540, -84, 74, .45), (250, 520, 95, .45), (560, -150, 60, .3)]; CAPS = [(376, 430, 78, .42), (-310, 440, 84, .42), (452, -318, 76, .36), (-470, 170, 70, .24), (-430, -330, 90, .2)]
    for x, z, r, k in BAIES: E -= k*gauss(x, z, r)
    for x, z, r, k in CAPS: E += k*gauss(x, z, r)
    terre = E > 0; lab, n = nd.label(terre); terre = nd.binary_fill_holes(lab == lab[N//2, N//2]); S = (nd.distance_transform_edt(terre)-nd.distance_transform_edt(~terre)).astype(np.float32)
    # les plages : 1 sable, 2 galets
    PL = [("est", 440, 92, 84, 1, 34), ("sud-ouest", -384, 300, 74, 1, 30), ("crique du nord", 66, -454, 70, 2, 22), ("grotte", -470, -92, 46, 1, 16), ("pecheurs", 262, 452, 46, 1, 15), ("port", -40, 452, 40, 1, 10)]
    plage = np.zeros((N, N), np.float32); GEN = np.zeros((N, N), np.int8); LAR = np.full((N, N), 1., np.float32)
    for _, x, z, r, q, l in PL: d = np.hypot(X-x, Z-z)/r+.12*noise(X/17, Z/17, int(x)+9); k = 1-smooth((d-.8)/.25); m = k > plage; plage[m] = k[m]; GEN[m] = q; LAR[m] = l
    # ---- 2. les collines et la montagne
    ar = 1-np.abs(noise(X/96, Z/96, 2320)); fin = 1-np.abs(noise(X/38, Z/38, 2321))
    F = 70+11*smooth(S/190)+9*fbm(X, Z, 150, 2322)*smooth(S/60)+3.4*fbm(X, Z, 44, 2323)*smooth(S/40)
    F += 58*gauss(-232, -306, 150, 96, -.25)*(.55+.45*ar)+26*gauss(-330, -214, 80, 70)*(.5+.6*ar)+20*gauss(200, -262, 130, 80)*(.5+.6*ar)+17*gauss(330, -78, 62, 58)+13*gauss(-372, 40, 90, 80)*ar+15*gauss(330, 210, 90, 70)*(.4+.7*ar)+12*gauss(-60, 200, 80, 60)*ar+18*gauss(60, -420, 130, 50)*(.5+.6*ar)+12*gauss(-300, 330, 80, 60)
    bt = smooth((fbm(X, Z, 118, 2325)-.17)/.10)*smooth((S-34)/40)*(1-smooth(gauss(-232, -306, 150, 100)/.5)); F += bt*(9+6*ar)   # des plateaux aux flancs de colonnes, semes dans la foret
    pic = np.clip(1-np.hypot((X+246)/74, (Z+322)/62), 0, 1); F += 54*pic**1.25*(.7+.4*fin)+30*np.clip(1-np.hypot((X+172)/40, (Z+352)/34), 0, 1)**1.2+24*np.clip(1-np.hypot((X+330)/44, (Z+276)/40), 0, 1)**1.2
    def borne(F, s, n):
        for _ in range(n): F = np.minimum(F, np.minimum.reduce([np.roll(F, d, a) for d in (-1, 1) for a in (0, 1)])+s)
        return F
    F = borne(F, 1.15+1.3*smooth((F-104)/22)+.7*smooth((noise(X/40, Z/40, 2343)+.2)/.6), 70)
    # ---- 3. la cote : des gradins de cubes, hauts ou bas selon l'endroit
    hf = 6+15*smooth((noise(X/110, Z/110, 2350)+.35)/1.)+5*gauss(452, -318, 90)+9*gauss(-430, -330, 100)+7*gauss(-500, -90, 90)
    bord = 62.4+hf*smooth((S-.5+3*noise(X/13, Z/13, 2353))/11)+S*.10; sable = 62.35+.055*np.minimum(np.maximum(S, 0), LAR)+np.maximum(0, S-LAR)*.62+.8*noise(X/9, Z/9, 2354)*smooth((S-LAR)/6)
    cote = mix(bord, sable, plage); k = smooth((S-30-26*plage)/40); F = np.where(S > 0, mix(np.minimum(np.maximum(cote, 62.2), np.maximum(F, 66)), F, k), F); m = np.maximum(0, -S)
    fond = mix(57-7*smooth(m/9)-.17*m, 61.9-.075*m-.0012*m*m, plage)+1.6*noise(X/21, Z/21, 2355)*smooth(m/20); F = np.where(S <= 0, np.clip(fond, 22, 61.9), F)
    F = np.where(S > 6, F+42*gauss(-374, -376, 58, 33)*smooth((S-6)/20)-28*gauss(-447, -322, 20, 17)*smooth((S-10)/16), F)   # la butte de la mine d'or, et le vide sous sa voie
    # ---- 4. l'eau douce
    WL = np.zeros((N, N), np.int16); g["F"] = F
    def lit(s, best, lv, w, prof, serre):
        if not best.size: return
        F = g["F"]; f = F[s]; ee = np.maximum(0, best-w); f2 = np.minimum(f, lv+1.4+np.maximum(0, ee-2.5)*serre*(.5+.9*smooth((noise(X[s]/36, Z[s]/36, 2361)+.2)/.6))+.035*ee**1.6); f2 = np.where(ee < 5, np.maximum(f2, lv+.9+.2*ee), f2); eau = best <= w; f2 = np.where(eau, np.maximum(lv-prof*np.clip((w-best)/2.4+.3, .3, 1)+.4, 20), f2)
        t = (ee < 60) & (S[s] > -30) & ~(~eau & (WL[s] > 0)); f[t] = f2[t]; q = eau & (S[s] > -24); WL[s][q] = np.rint(lv[q]).astype(np.int16)
    def cours(pts, w=4.5, prof=3, serre=.5, larges=None):
        P_ = []
        for (x, z, l), (x2, z2, l2) in zip(pts, pts[1:]):
            n = max(2, int(np.hypot(x2-x, z2-z)//9)); dx, dz = z2-z, x-x2; ln = np.hypot(dx, dz)
            for t in range(n): f = t/n; o = 8*np.sin(np.pi*f)*np.sin(f*7+x)*(1 if n > 3 else 0); P_.append((x+(x2-x)*f+dx/ln*o, z+(z2-z)*f+dz/ln*o, l))
        P_.append(pts[-1]); g.setdefault("TRACES", []).append([(float(a), float(b), float(c)) for a, b, c in P_]); x0, x1, z0, z1 = min(p[0] for p in P_)-60, max(p[0] for p in P_)+60, min(p[1] for p in P_)-60, max(p[1] for p in P_)+60; s = (slice(max(0, int(x0)-X0), max(0, int(x1)-X0)), slice(max(0, int(z0)-Z0), max(0, int(z1)-Z0))); XX, ZZ = X[s], Z[s]; XX, ZZ = XX+1.8*noise(XX/5, ZZ/5, 2363), ZZ+1.8*noise(XX/5, ZZ/5, 2364); best = np.full(XX.shape, 1e9); lv = np.zeros(XX.shape)
        for (a, b, l), (c, d, _) in zip(P_, P_[1:]): q = max(1e-6, (c-a)**2+(d-b)**2); t = np.clip(((XX-a)*(c-a)+(ZZ-b)*(d-b))/q, 0, 1); e = np.hypot(XX-a-t*(c-a), ZZ-b-t*(d-b)); m = e < best; best[m] = e[m]; lv[m] = l
        lit(s, best+1.8*noise(XX/13, ZZ/13, 2360)+1.0*noise(XX/5, ZZ/5, 2362), lv, w, prof, serre)
    def lac(x, z, r, l, prof=5, rz=None, br=.16): s = (slice(max(0, int(x-r-70)-X0), max(0, int(x+r+70)-X0)), slice(max(0, int(z-r-70)-Z0), max(0, int(z+r+70)-Z0))); d = np.hypot(X[s]-x, (Z[s]-z)*(r/(rz or r)))*(1+br*noise(X[s]/17, Z[s]/17, int(x+z))); lit(s, d, np.full(d.shape, float(l)), r, prof, .55)
    def cirque(x, z, r, haut, bas, dx, dz, prof=1.):
        """Une paroi en gradins sous une grande chute : le haut derriere, le bas devant (vers dx, dz)."""
        F = g["F"]; u = (X-x)*dx+(Z-z)*dz-.006*((X-x)*dz-(Z-z)*dx)**2*prof; v = np.abs((X-x)*dz-(Z-z)*dx); k = smooth((r-v)/(r*.4))*smooth((r*1.15-np.abs(u))/(r*.45)); g["F"] = mix(F, np.where(u < 0, np.maximum(F, haut+1.5+np.maximum(0, v-8)*.30), np.minimum(F, bas+2+np.maximum(0, v-20)*.4+np.maximum(0, u-18)*.1)), k)
    # la grande chute a etages : un bassin d'altitude, une chute haute, un palier, trois chutes cote a cote, le grand bassin
    cirque(-166, -204, 46, 124, 104, .35, .94); cirque(-158, -182, 46, 104, 88, .35, .94)
    lac(-186, -246, 13, 124, 4); cours([(-186, -246, 124), (-172, -214, 124), (-169, -207, 124), (-168, -205, 104), (-160, -186, 104)], 6.5, 3, 1.2); lac(-163, -194, 17, 104, 4, 8); [cours([(-163+u, -194, 104), (-157+u*1.15, -183-abs(u)*.12, 104), (-154+u*1.2, -178-abs(u)*.12, 88), (-150+u, -164, 88)], 3.6 if u else 4.6, 3, 1.2) for u in (0, -13, 12)]; lac(-150, -152, 27, 88, 6, 19)
    cours([(-146, -150, 88), (-168, -118, 88), (-173, -112, 83), (-196, -88, 82), (-200, -82, 77), (-222, -56, 76), (-226, -50, 74), (-232, -30, 74)], 5.5, 3); lac(-240, -14, 60, 74, 7, 50, .22)
    cours([(-236, 30, 74), (-222, 64, 74), (-219, 70, 71), (-216, 96, 70), (-212, 130, 70), (-208, 136, 68), (-176, 178, 68), (-156, 204, 66), (-152, 250, 66), (-146, 282, 65), (-142, 288, 64), (-170, 340, 63), (-186, 400, 62), (-190, 470, 62)], 7.5, 3)
    # la riviere de l'est : un etang des collines, le moulin a eau, le flanc du fort, les douves, l'auberge du pont
    lac(232, -196, 17, 98, 4); cours([(232, -196, 98), (206, -150, 98), (202, -144, 94), (186, -112, 93), (170, -106, 93), (160, -103, 86), (150, -66, 85), (146, -58, 80), (138, -10, 79), (137, -2, 75), (138, 60, 74), (137, 68, 70), (132, 118, 69), (124, 140, 66)], 4.6, 3, .8)
    cours([(-112, 144, 66), (-60, 144, 66), (0, 141, 66), (60, 143, 66), (124, 142, 66)], 5.6, 4, 1.5); cours([(-140, 96, 74), (-128, 110, 74), (-124, 114, 66), (-114, 146, 66)], 4.5, 3, 1.2); lac(-118, 138, 13, 66, 4); lac(-146, 86, 8, 74, 3)
    cours([(122, 144, 66), (150, 186, 66), (176, 214, 66), (180, 262, 65), (184, 268, 63), (178, 320, 63), (168, 372, 62), (150, 430, 62), (146, 490, 62)], 6.5, 3)
    # la cascade de la mer, au nord-ouest ; le ruisseau de la mine ; celui de la crique du nord
    cours([(-300, -250, 112), (-342, -262, 111), (-348, -264, 103), (-384, -276, 102), (-392, -279, 94), (-428, -292, 93), (-436, -295, 84), (-446, -299, 84), (-450, -300, 76), (-460, -304, 75), (-466, -306, 62), (-500, -316, 62)], 4.6, 3, 1.)
    cours([(130, -300, 92), (116, -340, 91), (112, -346, 84), (92, -392, 83), (88, -398, 76), (80, -424, 75), (78, -430, 67), (72, -450, 66), (70, -456, 62), (66, -500, 62)], 3.4, 2, .9); lac(134, -296, 10, 92, 3)
    # le torrent du chateau en ruine : il tombe au pied du pont, tourne devant les murailles et file vers la mer ; le ruisseau du colosse
    lac(277, -388, 6, 90, 3); cours([(277, -386, 90), (276, -352, 90), (276, -346, 90), (277, -341, 80), (278, -312, 79), (281, -304, 79), (284, -297, 72), (300, -276, 72), (330, -264, 72), (392, -262, 71), (400, -262, 66), (452, -262, 65), (470, -258, 65), (478, -256, 62), (500, -253, 62)], 4.6, 3, 1.4)
    cours([(484, -150, 84), (490, -154, 84), (494, -156, 78), (502, -161, 77), (506, -163, 70), (514, -168, 69), (517, -170, 62), (522, -171, 62)], 3.4, 2, .9)
    F = g["F"]; WL[(WL <= MER) & (S < 6)] = 0
    for x, z, r, h in ((-262, -24, 9, 4), (-222, 4, 6, 3), (-252, 18, 5, 2), (-206, -26, 4, 2)): d = np.hypot(X-x, Z-z)/r*(1+.3*noise(X/6, Z/6, int(x)+3)); q = d < 1; F[q] = 74.9+np.rint(h*(1-d[q]**2)); WL[q] = 0
    # ---- 5. les esplanades : la ville forte et les lieux
    def impose(d, y, s=1.3, eau=True):
        nonlocal F
        e = np.maximum(0, d-1); q = (d < 60) & ((WL == 0) if eau else True); lo, hi = y+.9-s*e-.02*e*e, y+.9+s*e+.02*e*e; F = np.where(q, np.clip(F, np.where(S > 2, lo, -99), hi), F)
    def rect(x0, z0, x1, z1): return np.hypot(np.maximum(np.maximum(x0-X, X-x1), 0), np.maximum(np.maximum(z0-Z, Z-z1), 0))
    dp = np.full((N, N), -1e9)
    for (a, b), (c, d) in zip(FORT, FORT[1:]+FORT[:1]): L = np.hypot(c-a, d-b); dp = np.maximum(dp, ((X-a)*(d-b)-(Z-b)*(c-a))/L*-1)   # distance signee au mur, positive dehors
    dp = np.where(gauss(0, 20, 400) > 0, dp, 1e9); s_ = np.sign(((0-FORT[0][0])*(FORT[1][1]-FORT[0][1])-(20-FORT[0][1])*(FORT[1][0]-FORT[0][0]))*-1); dp = -dp*s_ if s_ > 0 else dp
    if dp[I(0, 20)] > 0: dp = np.full((N, N), -1e9); [dp.__setitem__(slice(None), np.maximum(dp, ((X-a)*(d-b)-(Z-b)*(c-a))/np.hypot(c-a, d-b))) for (a, b), (c, d) in zip(FORT, FORT[1:]+FORT[:1])]
    WL[dp < 3] = 0; F = np.where(dp < 3, YF+.9, F); q = (dp >= 3) & (dp < 46) & (WL == 0); e = np.maximum(0, dp-3); F = np.where(q, np.clip(F, YF-3-1.05*e, YF+1+.55*e), F)   # le pied des murs descend en gradins
    q = (np.abs(X) < 9) & (Z > 126) & (Z < 200); F = np.where((np.abs(X) < 14) & (Z > 149) & (Z < 196) & (WL == 0), np.minimum(np.maximum(F, YF+.9-.0*(Z-149)-np.maximum(0, np.abs(X)-7)*1.2), YF+.9+np.maximum(0, np.abs(X)-7)*.8), F)
    F = np.where(rect(*DONJON) < 1, YD+.9, F); PADS = {}; plats = (dp < 3)
    for n, (x, z, a, b, y) in LIEUX.items():
        s = rect(x-a, z-b, x+a, z+b); y = int(round(float(np.median(F[(s <= 0) & (WL == 0) & (S > 0)])))) if y is None else y; PADS[n] = (x-a, z-b, x+a, z+b, y); WL[(s < 1) & (n not in ("chantier", "port"))] = 0 if n not in ("scierie", "moulin_eau") else WL[(s < 1)]; impose(s+(4*noise(X/15, Z/15, 2391)+2*noise(X/6, Z/6, 2392)-2 if n == "chateau" else 0), y, 2.7 if n == "chateau" else 1.7 if n == "mine_or" else .9 if n not in ("phare", "capitaine", "vigie") else 1.5); F = np.where((s <= 0) & (n in ("port", "chantier", "pecheurs")), y+.9, F); plats |= (s < 2) & (WL == 0)
    x, z, a, b, y = PONT; [impose(rect(x+c-13, z-b, x+c+13, z+b), y, 1.2) for c in (-a-8, a+8)]
    if 1:   # le petit bassin de la chute sort du pied du mur
        pres = nd.maximum_filter(WL, 5) > 0; F = np.where((WL == 0) & (S > 0) & ~pres & ~plats, np.minimum(F, borne(F, 1.6+1.5*smooth((F-104)/20)+1.6*smooth((nd.maximum_filter(WL, 41)-86)/10), 24)), F)
    # ---- 6. la roche : tout ce qui est raide se casse en colonnes de cubes
    gr = np.hypot(*np.gradient(nd.gaussian_filter(F, 2.2))); q0 = ~plats & (WL == 0) & (S > -14)
    def cellules(F, c, sd, amp, jit=0.):
        i = np.floor((X+jit*noise(X/29, Z/29, sd+1))/c); k = np.floor((Z+jit*noise(X/29, Z/29, sd+2))/c); cx = np.clip((i*c+c/2-X0).astype(int), 0, N-1); cz = np.clip((k*c+c/2-Z0).astype(int), 0, N-1); return F[cx, cz]+amp*(hsh(i, k, sd)*2-1), hsh(i, k, sd+5)
    roc = smooth((gr-.62+.22*smooth((F-104)/14))/.35)*q0; haut = smooth((F-100)/14)*smooth((S-30)/30); G3, h3 = cellules(F, 3, 2371, 1.5); G5, h5 = cellules(F, 5, 2372, 3.6, 0); G4, h4 = cellules(F, 4, 2373, 2.2)
    Fr = np.where(haut > .5, np.where(noise(X/33, Z/33, 2374) > -.1, G5, G4), np.where(noise(X/27, Z/27, 2375) > .15, G4, G3)); F = np.where(roc > .5, np.rint(Fr)+.9, F)
    cot = q0 & (S > -10) & (S < 15) & (plage < .4); Gc, hc = cellules(np.where(S > 0, F, np.maximum(F, 62+S*1.5)), 3, 2376, 2.4); F = np.where(cot, np.rint(np.where(S < 0, np.where(hc > .62, Gc, F), Gc))+.9, F); ROC = (roc > .5) | cot
    # des affleurements : des paquets de cubes de 2 a 4 blocs qui sortent de l'herbe, plus serres pres de l'eau
    c = 3; i, k = np.floor(X/c), np.floor(Z/c); h = hsh(i, k, 2381); d_eau = nd.distance_transform_edt(WL == 0); am = noise(X/19, Z/19, 2382)+.45*noise(X/7, Z/7, 2383); seuil = .97-.10*smooth((am-.25)/.3)-.17*smooth((13-d_eau)/9)-.10*smooth((8-np.abs(S-9))/5)
    b = (h > seuil) & ~plats & (WL == 0) & (S > 4) & (plage < .6) & (d_eau > 1.5) & (roc < .5); hb = 1+(h-seuil)/(1-seuil)*1.9; Gb = cellules(F, c, 2384, 0)[0]; F = np.where(b, np.rint(np.maximum(F, Gb+hb))+.9, F); ROC |= b
    # et des rochers dans l'eau douce et dans la mer
    lg = nd.distance_transform_edt(WL > 0); q = (WL > 0) & (lg < 7) & (h > .955-.05*smooth((3-nd.distance_transform_edt(WL > 0))/2)); F = np.where(q, WL+np.rint(hsh(i, k, 2385)*2.2-.6)+.9, F); caillou = q & (F > WL+.5); WL[caillou] = 0; ROC |= q
    rg = np.random.default_rng(23); IL = []
    for _ in range(6000):
        if len(IL) >= 46: break
        x, z = rg.uniform(-600, 600, 2); a, b_ = I(x, z); s = -S[a, b_]
        if 7 < s < 62 and plage[a, b_] < .2 and not (-240 < x < 330 and z > 380) and all(np.hypot(x-u, z-v) > 24 for u, v, *_ in IL): IL.append((x, z, rg.uniform(2.5, 8), rg.uniform(1.5, 14)))
    ARCHE = (478, -352); IL += [(518, -322, 8, 24), (536, -362, 6, 17), (500, -392, 5, 9), (548, -330, 3.4, 5)]
    for x, z, r, hh in IL: d = np.maximum(np.abs(np.floor((X-x)/2.5)*2.5+1.2), np.abs(np.floor((Z-z)/2.5)*2.5+1.2))/r+.35*(hsh(np.floor((X-x)/2.5), np.floor((Z-z)/2.5), int(x)+700)-.5); q = d < 1.7; F[q] = np.maximum(F[q], np.rint(np.where(d[q] < 1.25, 61+hh*(1-np.clip(d[q]-.2, 0, 1)**1.7), 58-(d[q]-1.25)*9))+.9); ROC |= q & (S < 3)
    # ---- 7. l'eau reste dans son lit
    v8 = nd.maximum_filter(WL, 3); berge = (WL == 0) & (v8 > 0) & (S > 0); F = np.where(berge, np.maximum(F, v8+.6), F); q = (S > 4) & (WL == 0) & (F < 63.4) & (plage < .3); F[q] = 63.4
    H_ = (np.ceil(F)-1).astype(np.int16); H_[berge] = np.maximum(H_[berge], v8[berge]); f = F-np.floor(F); DEMI = (f > .02) & (f <= .5) & (WL == 0) & ~berge & (S > 3) & (H_ >= 64) & ~plats & ~ROC; H_[DEMI] -= 1
    l_ = H_+1+.5*DEMI; m_ = nd.median_filter(l_, 3); q = (np.abs(l_-m_) >= .5) & ~ROC & (WL == 0) & ~berge & (S > 3) & (H_ >= 64) & ~plats & (gr < .8); l_[q] = m_[q]; H_[q] = np.ceil(l_[q]-.5).astype(np.int16)-1; DEMI[q] = l_[q]-np.floor(l_[q]) > .25
    return dict(F=F.astype(np.float32), H=H_, S=S, plage=plage, GEN=GEN, LAR=LAR, WL=WL, ROC=ROC, DEMI=DEMI, plats=plats, dp=dp.astype(np.float32), gr=gr.astype(np.float32), haut=haut.astype(np.float32), IL=np.array(IL), PADS=np.array([PADS[n] for n in LIEUX]), TR=np.array([(j, *p) for j, t in enumerate(g["TRACES"]) for p in t]))
cle = hashlib.md5(open(os.path.abspath(__file__), "rb").read()+str((X0, Z0, N)).encode()).hexdigest()[:12]; _f = f"/tmp/ile/r23_{cle}.npz"
if not os.path.exists(_f): [os.remove("/tmp/ile/"+q) for q in os.listdir("/tmp/ile") if q.startswith("r23_") and str(N) == "1280"]; np.savez(_f, **calcul())
_d = np.load(_f); F, S, plage, GEN, LAR, WL, ROC, DEMI, plats, dp, gr, haut = (_d[k] for k in ("F", "S", "plage", "GEN", "LAR", "WL", "ROC", "DEMI", "plats", "dp", "gr", "haut")); H[:] = _d["H"]; PADS = {n: tuple(int(v) for v in q) for n, q in zip(LIEUX, _d["PADS"])}; IL = _d["IL"]; TR = _d["TR"]
def carte(path, sup=None):
    from PIL import Image
    im = np.zeros((N, N, 3)); h = H.astype(float); w = (h < 62) & (WL == 0); im[...] = np.stack([90+(h-63)*1.2, 118+(h-63)*.7, 50+(h-63)*.9], -1); im[w] = np.stack([20+(h[w]-20)*1.0, 60+(h[w]-20)*2.2, 130+(h[w]-20)*1.6], 1); im[(plage > .5) & ~w & (S < LAR)] = (230, 200, 140); im[ROC & ~w] = np.stack([110+(h-63)*.9]*3, -1)[ROC & ~w]; im[plats] = im[plats]*.6+np.array((200, 120, 60))*.4; im[WL > 0] = (40, 120, 220)
    if sup is not None: im[sup > 0] = im[sup > 0]*.2+np.array((250, 220, 180))*.8
    sh = np.clip(1+.10*(np.roll(h, -1, 0)-h+np.roll(h, -1, 1)-h), .5, 1.45); im *= sh[..., None]
    for v in range(-600, 601, 100): im[v-X0, :] *= .88; im[:, v-Z0] *= .88
    I_ = Image.fromarray(im.clip(0, 255).astype(np.uint8).transpose(1, 0, 2)); I_.save(path)
if __name__ == "__main__": print("terre", round(float((S > 0).mean()*N*N/1e6), 2), "M blocs, sommet", H.max(), PADS); carte("/tmp/a/carte.png")
