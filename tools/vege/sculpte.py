"""Les arbres sculptes d'Elyshimasi. Un arbre = un squelette (racines, brins du tronc, grosses branches, secondaires, rameaux), puis des bouquets au bout
des rameaux ; le tout est taille dans des cubes d'un quart de bloc, ombre d'avance, et range par blocs (les « morceaux »).
Le repere : x, z au sol, y vers le haut, en blocs ; le pied est au milieu de la case (0, 0, 0)."""
import ctypes
import numpy as np
from scipy import ndimage as nd
Q4 = 4; NIV = 13; NUANCE = {"cube_cerisier": (.62, 1.06, .80), "cube_olivier": (1.05, .92, 1.25), "cube_pin": (1.12, .88, 1.15), "cube_cypres": (1.12, .88, 1.10), "cube_erable": (.70, 1.25, 1.2), "cube_erable_vert": (1.05, .88, 1.2), "cube_figuier": (1.1, .85, 1.1), "cube_laurier": (1.1, .88, 1.05), "cube_bosquet": (1.1, .85, 1.15)}   # l'ombre ne grisaille pas : elle se charge de couleur
FACE = np.dtype([("x", "i4"), ("y", "i4"), ("z", "i4"), ("d", "u1"), ("plan", "u1"), ("u0", "u1"), ("u1", "u1"), ("v0", "u1"), ("v1", "u1"), ("tex", "u1"), ("ton", "u1")]); SO = None
BOIS, FEUILLE, MOUSSE, FLEUR = 1, 2, 3, 4
unit = lambda v: np.asarray(v, float)/max(1e-9, np.linalg.norm(v))
sph = lambda az, el: np.array((np.cos(az)*np.cos(el), np.sin(el), np.sin(az)*np.cos(el)))
def spline(P, pas=.12):
    """Une courbe lisse qui passe par les points (Catmull-Rom)."""
    P = np.asarray(P, float)
    if len(P) == 2: n = max(2, int(np.linalg.norm(P[1]-P[0])/pas)+1); return P[0]+(P[1]-P[0])*np.linspace(0, 1, n)[:, None]
    A = np.concatenate([[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]); o = []
    for i in range(1, len(A)-2):
        a, b, c, d = A[i-1:i+3]; n = max(2, int(np.linalg.norm(c-b)/pas)+1); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o+[P[-1:]])
class Trait:
    """Un morceau de bois : les points de sa courbe et sa grosseur le long."""
    def __init__(s, p, r): s.p, s.r = p, r; d = np.linalg.norm(np.diff(p, axis=0), axis=1); s.l = np.concatenate([[0], np.cumsum(d)]); s.L = s.l[-1]
    def i(s, t): return int(np.clip(np.searchsorted(s.l, t*s.L), 0, len(s.p)-1))
    def dir(s, t): i = s.i(t); a, b = max(0, i-2), min(len(s.p)-1, i+2); return unit(s.p[b]-s.p[a])
class Arbre:
    def __init__(s, ess, feu, g, taille=(16, 26, 16)): s.ess, s.feu, s.R, s.g = ess, feu, np.random.default_rng(g), g; s.bois, s.bouq = [], []; s.mousse = 0.; s.fond = 3; s.dim = taille
    # ------------------------------------------------------------ le squelette
    def tronc(s, pts, r0, r1, puis=1.): p = spline(pts); t = Trait(p, None); q = t.l/t.L; t.r = r0+(r1-r0)*q**puis; s.bois.append(t); return t
    def pousse(s, o, d0, d1, L, r0, r1=.07, ondule=.16):
        """Une branche : elle part vers d0, finit vers d1, et ondule doucement (deux sinus lents, jamais de zigzag)."""
        n = max(4, int(L/.12)); d0, d1 = unit(d0), unit(d1); a = unit(np.cross(d0, (0, 1, .013))); b = np.cross(d0, a); f = s.R.random(4)*6.28; k = s.R.uniform(.7, 1.3, 2); P_ = [np.asarray(o, float)]
        for i in range(n):
            t = i/n; e = t*t*(3-2*t); d = unit(d0*(1-e)+d1*e+ondule*(a*np.sin(f[0]+t*5.2*k[0])+b*.7*np.sin(f[1]+t*4.4*k[1]))*min(1, t*4)); P_.append(P_[-1]+d*L/n)
        P_ = np.array(P_); q = np.linspace(0, 1, n+1); t = Trait(P_, r0+(r1-r0)*q**.8); s.bois.append(t); return t
    def rameaux(s, b, n, de=.3, L=None, ang=.9, monte=.25, rap=.55, plan=.45, r=.62, fin=.92, cote=None):
        """n branches le long de b, une fois a gauche une fois a droite, de plus en plus courtes vers le bout."""
        o = []; L = L or b.L*rap; c = cote or (1 if s.R.random() < .5 else -1)
        for i in range(n):
            t = de+(fin-de)*(i+.5+s.R.uniform(-.28, .28))/n; d = b.dir(t); h = unit(np.cross(d, (0, 1, .011))); v = np.cross(h, d); w = s.R.normal(0, plan)*.8; c = -c; e = unit(h*c*np.cos(w)+v*np.sin(w)); a = ang*s.R.uniform(.8, 1.2); d0 = unit(d*np.cos(a)+e*np.sin(a)); d1 = unit(d0*.75+d*.35+np.array((0, monte, 0))); l = L*(1.12-.55*(t-de)/(1-de+1e-6))*s.R.uniform(.78, 1.2)
            i_ = b.i(t); o.append(s.pousse(b.p[i_], d0, d1, l, max(.09, min(b.r[i_]*.8, b.r[i_]*r*.82+.01, .30))))
        return o
    def brins(s, axe, r, L, vrille=.8, coeur=.55, rac=2.4, serre=.46, gros=.62):
        """Un tronc noueux : chaque brin sort de terre en racine, monte en s'enroulant autour de l'axe, puis devient une grosse branche.
        L : (hauteur de la fourche en part de l'axe, azimut, elevation du depart, elevation du bout, longueur)."""
        A = spline(axe); T = Trait(A, None); H = T.L; out = []; serre, gros, coeur = (.16, .72, coeur and .95) if r < .36 else (serre, gros, coeur)
        for f, az, e0, e1, l in L:
            q = np.linspace(0, f, max(5, int(f*H/.35))); P_, rr = [], []; rs = r*gros*s.R.uniform(.9, 1.1); a0 = az-vrille*f; u = np.array((np.cos(a0), 0, np.sin(a0))); k = rac*s.R.uniform(.75, 1.2); w = s.R.uniform(-.35, .35); u2 = np.array((np.cos(a0+w), 0, np.sin(a0+w)))
            for d, y, g in ((k*r, -.55, .34), (k*r*.62, -.05, .55)): P_.append(A[0]+u2*d+(0, y, 0)); rr.append(rs*g)
            for t in q:
                i = T.i(t); a = az-vrille*(f-t); e = r*serre*(1+.75*np.exp(-t*H/(.8*r+.2)))*(1+.10*np.sin(t*7+az)); P_.append(A[i]+np.array((np.cos(a), 0, np.sin(a)))*e+(0, .25 if t == 0 else 0, 0)); rr.append(rs*(1-.16*t/f+.22*np.exp(-t*H/(.7*r+.2))))
            d0 = sph(az, e0); p = P_[-1]; P_.append(p+unit(d0+unit(P_[-1]-P_[-2]))*min(.8, l*.2)); rr.append(rs*.76); sp = spline(P_); tr = Trait(sp, np.interp(np.linspace(0, len(P_)-1, len(sp)), np.arange(len(P_)), rr)); s.bois.append(tr)
            out.append(s.pousse(sp[-1], unit(sp[-1]-sp[-4]), sph(az+s.R.uniform(-.25, .25), e1), l, rs*.76, .10, .20))
        q = np.array([A[0]+(0, -2.7, 0), A[0]+(0, .4, 0)]); q = spline(q); s.bois.append(Trait(q, np.full(len(q), max(.2, r*.95))))   # le pivot : invisible sous terre, il porte l'arbre dans les pentes
        if coeur: m = min(f for f, *_ in L); c = Trait(A[:T.i(m)+1], None); c.r = np.full(len(c.p), r*coeur); s.bois.append(c)
        return out
    def racines(s, r, n, L, g=.5):
        a = s.R.random()*6.28
        for i in range(n): q = a+i*6.283/n+s.R.uniform(-.35, .35); u = np.array((np.cos(q), 0, np.sin(q))); l = L*s.R.uniform(.7, 1.25); P_ = [(0, r*1.5, 0)+u*r*.35, (0, r*.55, 0)+u*r*.95, u*(r+l*.45)+(0, .02, 0), u*(r+l)+np.array((-u[2], 0, u[0]))*s.R.uniform(-.3, .3)*l+(0, -.4, 0)]; p = spline(P_); s.bois.append(Trait(p, np.linspace(r*g, r*g*.35, len(p))))
    # ------------------------------------------------------------ les bouquets : (centre, rayon, aplati, sorte)
    def bouquet(s, c, r, plat=.72, dy=0.): s.bouq.append((np.asarray(c, float)+(0, dy, 0), r, plat))
    def au_bout(s, l, r, plat=.72, le_long=0, dy=.1, var=.22):
        for b in l:
            q = r*s.R.uniform(1-var, 1+var); s.bouquet(b.p[-1], q, plat, dy)
            for j in range(le_long): t = 1-(j+1)*.30*s.R.uniform(.85, 1.15); t > .25 and s.bouquet(b.p[b.i(t)]+s.R.normal(0, .18, 3)*(1, .5, 1), q*s.R.uniform(.62, .85), plat, dy)
    # ------------------------------------------------------------ la taille
    def fini(s, feuillage, ton_bois=.16):
        pts = np.concatenate([b.p for b in s.bois]+[np.array([c for c, *_ in s.bouq])] if s.bouq else [b.p for b in s.bois]); m = max([r for _, r, _ in s.bouq], default=0)+1.6; lo = np.floor(pts.min(0)-m).astype(int); hi = np.ceil(pts.max(0)+m).astype(int); lo[1] = -s.fond; s.lo = lo; n = (hi-lo)*Q4; M = np.zeros(n, np.uint8); s.M = M; s.cube = np.zeros(n, np.int32); s.nc = 1
        g = [(np.arange(n[a])+.5)/Q4+lo[a]-.5 for a in range(3)]; s.gr = g   # le pied est au milieu de la case : x = 0 au centre du bloc
        s.gr[1] = (np.arange(n[1])+.5)/Q4+lo[1]
        feuillage(s)
        for b in s.bois:
            r = np.maximum(b.r, .10); der = None
            for p, q in zip(b.p, r):
                i = tuple(int(np.floor((p[a]-lo[a]+(.5 if a != 1 else 0))*Q4)) for a in range(3))
                if q < .15:
                    if all(0 <= i[a] < n[a] for a in range(3)):
                        if der is not None and sum(abs(u-v) for u, v in zip(i, der)) > 1 and max(abs(u-v) for u, v in zip(i, der)) == 1: [M.__setitem__(e, BOIS) for e in ((der[0], i[1], der[2]), (i[0], i[1], der[2])) if M[e] == 0]
                        if M[i] == 0: M[i] = BOIS   # un rameau fin ne perce pas les feuilles
                        der = i
                    continue
                e = int(q*Q4)+1; sl = tuple(slice(max(0, i[a]-e), min(n[a], i[a]+e+1)) for a in range(3)); d = (g[0][sl[0]]-p[0])[:, None, None]**2+(g[1][sl[1]]-p[1])[None, :, None]**2+(g[2][sl[2]]-p[2])[None, None, :]**2; M[sl][d <= q*q] = BOIS
        for _ in range(2): vide = (M == 0) & (nd.uniform_filter((M > 0).astype(np.float32), 3, mode="constant") > .62); bois_ = nd.uniform_filter((M == BOIS).astype(np.float32), 3, mode="constant") > .30; M[vide & bois_] = BOIS; M[vide & ~bois_] = FEUILLE   # les petites poches ou l'oeil n'entre pas sont bouchees
        s.ombre(ton_bois); return s
    def ombre(s, ton_bois):
        """Chaque air voisin recoit un ton : sombre dans les creux et sous la couronne, clair au bord et au-dessus."""
        M = s.M; o = (M > 0).astype(np.float32); pres = nd.uniform_filter(o, 5, mode="constant"); loin = nd.uniform_filter(o, (15, 11, 15), mode="constant"); sur = nd.uniform_filter(np.roll(o, -7, 1), (7, 13, 7), mode="constant"); t = 1.34-.66*pres-.42*loin-.46*sur; n2 = tuple(q//2 for q in M.shape); air = (1-o).reshape(n2[0], 2, n2[1], 2, n2[2], 2); t = np.kron((t.reshape(n2[0], 2, n2[1], 2, n2[2], 2)*air).sum((1, 3, 5))/np.maximum(1, air.sum((1, 3, 5))), np.ones((2, 2, 2), np.float32)); s.t = (np.clip(t, .30, 1)*255).astype(np.uint8)
        n = M.shape; h = np.random.default_rng(s.g+7); pal = h.random(4096).astype(np.float32); b = np.ones(n, np.float32); f = M == FEUILLE; b[f] = .80+.23*pal[s.cube[f] % 4096]; f = M == FLEUR; b[f] = .84+.18*pal[s.cube[f] % 4096]
        w = M == BOIS; x, y, z = np.nonzero(w); b[w] = 1-ton_bois*pal[(x//4*7+y//4*131+z//4*1009) % 4096]; y0 = -s.lo[1]*Q4
        if s.mousse:   # la mousse sur le dessus des vieux bois, pres du sol
            v = np.roll(M, -1, 1); haut = w & (v == 0); bruit = nd.gaussian_filter(h.random(n), 2.2); bruit = (bruit-bruit.mean())/bruit.std(); y_ = (np.arange(n[1])-y0)/Q4; M[haut & (bruit > 1.75-s.mousse*2.2+.16*np.maximum(0, y_)[None, :, None])] = MOUSSE
        s.b = (np.clip(b, 0, 1)*255).astype(np.uint8)
    def blocs(s):
        """Le maillage range par bloc : {case: faces}, et la boite de bois de chaque case (pour marcher et se cogner)."""
        global SO
        SO = SO or ctypes.CDLL("/tmp/ile/sculpte.so"); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); f = SO.maille; f.restype = ctypes.c_long; m, t, b = (np.ascontiguousarray(a) for a in (s.M, s.t, s.b)); k = f(q(m), q(t), q(b), *m.shape, NIV); c = np.ascontiguousarray(nd.binary_erosion(np.isin(m, (BOIS, FEUILLE, MOUSSE)), np.ones((3, 3, 3)), 2 if s.ess in ("cerisier", "cypres") and m.size > 90000 else 1) & (m == FEUILLE)).astype(np.uint8); SO.coeur.restype = ctypes.c_long; k = SO.coeur(q(m), q(c), *m.shape, 5); F = np.zeros(k, FACE); SO.copie(q(F)); F["x"] += s.lo[0]; F["y"] += s.lo[1]; F["z"] += s.lo[2]; return F
# ================================================================ les feuillages
def grille(s, c, r):
    n = s.M.shape; i = [int(np.floor((c[a]-s.lo[a]+(.5 if a != 1 else 0))*Q4)) for a in range(3)]; e = int(r*Q4)+3; return [slice(max(0, i[a]-e), min(n[a], i[a]+e+1)) for a in range(3)]
def cubes(s, c, r, plat, pas=2, bosse=.20, dessous=1.35, sorte=FEUILLE, garde=1.):
    """Une petite masse de cubes de « pas » voxels : une boule aplatie, bosselee en grand, plus plate dessous."""
    R = s.R; sl = grille(s, c, r*1.4); g = [s.gr[a][sl[a]] for a in range(3)]; pas = pas if isinstance(pas, tuple) else (pas,)*3; k = [np.arange(sl[a].start, sl[a].stop)//pas[a] for a in range(3)]; ce = [(k[a]*pas[a]+pas[a]/2)/Q4+s.lo[a]-(.5 if a != 1 else 0) for a in range(3)]
    x, y, z = ((ce[a]-c[a])/r for a in range(3)); y = np.where(y < 0, y*dessous, y)/plat; f = R.random(6)*6.28; X, Y, Z = x[:, None, None], y[None, :, None], z[None, None, :]; w = 1+bosse*(np.sin(X*3.1+f[0]+Z*1.3)*np.sin(Z*2.9+f[1])+.7*np.sin(Y*3.4+f[2]+X*2.2)*np.sin(Z*2.4+f[3]-X)); D = np.sqrt(X*X+Y*Y+Z*Z); m = D < w
    if garde < 1: h = R.random((k[0][-1]-k[0][0]+1, k[1][-1]-k[1][0]+1, k[2][-1]-k[2][0]+1)); m &= (h[np.ix_(k[0]-k[0][0], k[1]-k[1][0], k[2]-k[2][0])] < garde+1.6*(1-D)) 
    ids = s.nc+((k[0]-k[0][0])[:, None, None]*37+(k[1]-k[1][0])[None, :, None])*41+(k[2]-k[2][0])[None, None, :]; M = s.M[tuple(sl)]; m &= M == 0; M[m] = sorte; s.cube[tuple(sl)][m] = ids[m] if ids.shape == m.shape else np.broadcast_to(ids, m.shape)[m]; s.nc += int(R.integers(50, 900))
def frange(s, p, pas=1, bas=.6):
    """Quelques petits cubes en plus sur le pourtour : des fleurs, des feuilles qui depassent."""
    f = s.M == FEUILLE; ajout = np.zeros_like(f)
    for a, d in ((0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)): v = np.roll(f, d, a) & (s.M == 0); g = s.R.random(tuple((n+1)//2 for n in f.shape)); g = np.kron(g < p*(bas if (a, d) == (1, -1) else 1), np.ones((2, 2, 2), bool))[:f.shape[0], :f.shape[1], :f.shape[2]] if pas == 2 else s.R.random(f.shape) < p; ajout |= v & g
    s.M[ajout] = FEUILLE; s.cube[ajout] = s.R.integers(0, 1 << 20, int(ajout.sum()))
def fleuri(s):
    for c, r, plat in s.bouq: cubes(s, c, r*.90, plat, 2, .28, 1.3, garde=.78)
    frange(s, .006 if len(s.bouq) > 60 else .024)
def argente(s):
    """Olivier : un petit coeur, et des brins fins qui en sortent dans tous les sens, surtout vers le haut."""
    for c, r, plat in s.bouq:
        cubes(s, c, r*.90, plat, 2, .30, 1.2, garde=.74); n = int(4.5*r*r); a0 = s.R.random()*6.28
        for i in range(n):
            y = 1-1.5*(i+.5)/n; a = a0+i*2.4; q = np.sqrt(max(0, 1-y*y)); d = np.array((np.cos(a)*q, y*plat, np.sin(a)*q)); o = c+d*r*.55; e = unit(d+(0, .35, 0)); s.nc += 1
            for t in np.arange(0, r*.55+.15, .125):
                j = tuple(int(np.floor((o[b]+e[b]*t-s.lo[b]+(.5 if b != 1 else 0))*Q4)) for b in range(3))
                if all(0 <= j[b] < s.M.shape[b] for b in range(3)) and s.M[j] == 0: s.M[j] = FEUILLE; s.cube[j] = s.nc
def nuage(s):
    """Pin : des nuages plats et ronds, bombes dessus, nets dessous, faits de plusieurs coussins."""
    for c, r, plat in s.bouq: cubes(s, c, r, plat, (2, 1, 2), .18, 2.6)
    f = s.M == FEUILLE; x, y, z = np.nonzero(f); s.cube[f] = (x//2)*7919+(z//2)*104729+y//2*31; frange(s, .006)
def tour_de(n, f0, L, e0=.55, e1=.25, az=0., biais=0., vers=0., pas=2.4, haut=.25, var=.14):
    """n grosses branches en spirale. f0 : la plus basse fourche ; e0, e1 : pente au depart et au bout (celles du haut montent plus) ; biais : la couronne s'etire vers un cote."""
    q = np.random.default_rng(int(abs(az)*1000+n*77+L*10)); o = []
    for i in range(n): t = i/max(1, n-1); a = az+i*pas+q.uniform(-.25, .25); o.append((f0+(1-f0)*t, a, e0+haut*t+q.uniform(-.1, .1), e1+haut*t+q.uniform(-.1, .1), L*(1-.22*t)*(1+biais*np.cos(a-vers))*q.uniform(1-var, 1+var)))
    return o
# ================================================================ les cerisiers : une charpente en vase, un dome large, des bouquets ronds qui laissent voir le bois
def cerisier(g, axe, r, L, feu=(1.05, .8), n2=5, n3=3, rap=.52, monte=.25, vrille=.7, plat=.74, rac=2.6, mousse=0., long2=1, long3=0, ang=.85, tomb=0., coeur=.6, nr=0, pleure=0., ess="cerisier", tf="cube_cerisier", tb="ecorce_cerisier", taille=fleuri):
    s = Arbre(ess, tf, g); s.mousse = mousse; s.tb, s.tf = tb, tf; G = s.brins(axe, r, L, vrille, coeur, rac); nr and s.racines(r, nr, r*2.2); l_ = float(np.mean([q[4] for q in L]))
    if r > .4: c = np.array(axe[-1], float); G.append(s.pousse(c+(0, -.3, 0), (s.R.normal(0, .15), 1, s.R.normal(0, .15)), (s.R.normal(0, .5), .8, s.R.normal(0, .5)), l_*.62, r*.48, .10, .22))   # la fleche : elle ferme le milieu de la couronne
    for b in G:
        s.au_bout([b], feu[0], plat, long2); S2 = s.rameaux(b, max(2, int(round(n2*b.L/4))), .28, b.L*rap, ang, monte-tomb*.6)
        for c in S2:
            s.au_bout([c], feu[0]*.90, plat, 0); S3 = s.rameaux(c, n3 if c.L > 1.4 else max(1, n3-1), .35, c.L*.55, .8, monte-tomb, fin=.85); s.au_bout([q for q in S3 if s.R.random() < .74], feu[1], plat, long3)
            if pleure:   # le cerisier pleureur : des rameaux qui tombent comme une fontaine
                for t in (.45, .75, 1.):
                    o = s.pousse(c.p[c.i(t)], unit(c.dir(t)+(0, .25, 0)), (c.dir(t)[0]*.10, -1, c.dir(t)[2]*.10), pleure*s.R.uniform(.65, 1.25), .10, .07, .05)
                    for q in np.arange(.25, 1.02, .34/pleure): s.bouquet(o.p[o.i(q)], feu[1]*(1.-.45*q)*s.R.uniform(.85, 1.15), 1.35)
    return s.fini(taille)
O = (0, 0, 0)
CERISIERS = {
    # jeunes : un tronc fin, trois ou quatre branches qui montent
    "cer_jeune": lambda: cerisier(11, [O, (.15, 1., .05), (.1, 2., .15)], .24, tour_de(5, .66, 2.2, .85, .55, .3), (.68, .52), 5, 3, .55, coeur=.7),
    "cer_vase": lambda: cerisier(12, [O, (-.1, .9, .1), (.05, 1.9, .1)], .27, tour_de(6, .55, 2.6, 1.1, .7, 1.7, .1), (.66, .50), 5, 3, .5, coeur=.7),
    "cer_penche": lambda: cerisier(13, [O, (.45, .9, .1), (1.15, 1.8, .2), (2., 2.6, .1)], .30, tour_de(5, .55, 2.4, .6, .35, .2, .25, 0.), (.72, .55), 5, 3, .52, coeur=.7),
    "cer_boule": lambda: cerisier(14, [O, (.05, 1.2, -.1), (-.1, 2.3, 0)], .28, tour_de(8, .60, 1.9, .5, .5, 2.2, haut=.7), (.62, .50), 5, 3, .55, plat=.85, coeur=.7),
    # adultes
    "cer_adulte": lambda: cerisier(21, [O, (.4, 1.3, .1), (.35, 2.5, .4), (.7, 3.5, .3)], .48, tour_de(6, .55, 3.7, .65, .28, .4), (.95, .72), n2=5, mousse=.12),
    "cer_large": lambda: cerisier(22, [O, (-.35, 1.1, .2), (-.25, 2.2, .5), (-.6, 3.1, .5)], .52, tour_de(5, .55, 4.3, .5, .16, 1.1, .1, 2.), (1.05, .8), 4, 3, .5, .2, mousse=.12),
    "cer_vent": lambda: cerisier(23, [O, (.5, 1.2, -.1), (1.4, 2.4, .1), (2.5, 3.3, .2)], .50, tour_de(5, .50, 3.6, .5, .22, .2, .42, 0.), n2=4, mousse=.12),
    "cer_haut": lambda: cerisier(24, [O, (.2, 1.8, .15), (-.1, 3.6, .1), (.2, 5.2, -.1)], .48, tour_de(6, .52, 3.2, .75, .42, 2.6), n2=4, mousse=.1),
    # grands
    "cer_grand": lambda: cerisier(31, [O, (.8, 1.4, .2), (.9, 2.9, .5), (.4, 4.2, .6)], .82, tour_de(6, .55, 5.4, .5, .22, .2), (1.2, .92), 5, 3, mousse=.3),
    "cer_couche": lambda: cerisier(32, [O, (1.1, 1., .2), (2.6, 1.9, .1), (4.2, 3., .5)], .80, tour_de(6, .40, 4.9, .55, .2, .5, .2, .3), (1.2, .92), 5, 3, mousse=.35),
    "cer_double": lambda: cerisier(33, [O, (.1, .9, 0), (.1, 1.8, .1)], .86, [(.45, .2, 1.05, .45, 6.6), (.60, 3.2, 1.0, .35, 6.2), (.85, 1.7, .8, .3, 4.8), (1., 4.8, .85, .35, 5.)], (1.2, .92), 5, 3, mousse=.3),
    "cer_pleureur": lambda: cerisier(34, [O, (-.4, 1.7, .2), (.1, 3.5, .4), (-.2, 5.2, .1)], .70, tour_de(6, .60, 3.6, .75, .1, 1.3), (.95, .60), 4, 2, .5, .1, pleure=3.4, mousse=.25),
    # anciens, puis le geant
    "cer_ancien": lambda: cerisier(41, [O, (1.2, 1.4, .2), (1.6, 2.9, .7), (.9, 4.4, .9)], 1.20, tour_de(7, .42, 6.8, .42, .12, .3), (1.35, 1.0), 5, 3, .5, .2, 1.1, mousse=.5, rac=2.9, nr=3),
    "cer_tordu": lambda: cerisier(42, [O, (-1., 1.2, .5), (-.4, 2.7, 1.2), (.9, 4., 1.), (1.5, 5.2, .2)], 1.12, tour_de(7, .40, 6.2, .45, .15, 2.1, .25, .2), (1.35, 1.0), 5, 3, .5, .2, 1.4, mousse=.5, rac=2.9, nr=3),
    "cer_geant": lambda: cerisier(51, [O, (.9, 2.4, .3), (.5, 4.9, .9), (1.1, 7.4, .5)], 1.95, tour_de(9, .42, 9.6, .5, .16, .5, .08, 1.), (1.6, 1.15), 6, 3, .48, .22, 1., mousse=.6, rac=2.8, nr=5, plat=.68),
}
# ================================================================ les oliviers : large et bas, un tronc de cordes tordues qui se partage tot
def olivier(g, axe, r, L, feu=(.82, .64), n2=5, n3=3, vrille=1.7, rac=2.4, coeur=.38, mousse=.1, nr=0, serre=.52, gros=.52, rap=.52):
    s = Arbre("olivier", "cube_olivier", g); s.mousse = mousse; s.tb, s.tf = "ecorce_olivier", "cube_olivier"; G = s.brins(axe, r, L, vrille, coeur, rac, serre, gros); nr and s.racines(r, nr, r*1.8, .42)
    for b in G:
        s.au_bout([b], feu[0], .85, 1); S2 = s.rameaux(b, max(2, int(round(n2*b.L/3))), .25, b.L*rap, .95, .45, plan=.7)
        for c in S2: s.au_bout([c], feu[0]*.95, .85, 0); s.au_bout(s.rameaux(c, n3, .3, c.L*.6, .85, .4, plan=.8, fin=.85), feu[1], .85)
    return s.fini(argente, .24)
OLIVIERS = {
    "oli_jeune": lambda: olivier(61, [O, (.1, .7, 0), (.05, 1.3, .1)], .26, tour_de(4, .6, 1.8, .9, .6, .4), (.68, .52), 4, 2, 1.2),
    "oli_jeune2": lambda: olivier(62, [O, (-.25, .7, .1), (-.35, 1.4, .3)], .30, tour_de(5, .5, 2.0, .8, .45, 1.9, .2, 2.5), (.70, .54), 4, 2, 1.2),
    "oli_adulte": lambda: olivier(63, [O, (.3, .9, .1), (.2, 1.9, .3)], .62, tour_de(5, .55, 3.0, .75, .38, .3)),
    "oli_rond": lambda: olivier(64, [O, (-.2, .8, .3), (-.3, 1.7, .2)], .66, tour_de(6, .55, 2.7, .85, .5, 1.4), (.85, .66)),
    "oli_vent": lambda: olivier(65, [O, (.5, .7, 0), (1.3, 1.5, .1), (2., 2.2, .2)], .60, tour_de(5, .42, 2.9, .6, .28, .1, .40, 0.)),
    "oli_double": lambda: olivier(66, [O, (0, .5, .1), (0, 1., .1)], .70, [(.5, .1, 1.0, .5, 3.6), (.6, 3.1, .95, .45, 3.7), (.9, 1.5, .8, .4, 3.), (1., 4.6, .8, .4, 3.)]),
    "oli_ancien": lambda: olivier(67, [O, (.5, 1., .2), (.3, 2.2, .5)], 1.12, tour_de(6, .5, 3.9, .7, .3, .3), (.9, .7), 5, 3, 2.0, 2.3, .30, .3, 3),
    "oli_creux": lambda: olivier(68, [O, (-.3, 1.1, .2), (-.6, 2.3, .1)], 1.25, tour_de(6, .55, 3.7, .75, .3, 1.), (.9, .7), 5, 3, 1.5, 2.2, None, .3, 3, .74, .44),
    "oli_noueux": lambda: olivier(69, [O, (.9, .8, .2), (1.2, 1.9, .9), (.4, 2.9, 1.1)], 1.0, tour_de(6, .45, 3.8, .6, .25, 2.4, .2, 4.), (.9, .7), 5, 3, 2.4, 2.4, .30, .3, 3),
}
# ================================================================ les pins japonais : un tronc penche, des branches a plat, des nuages d'aiguilles bien separes
def pin(g, axe, r, L, feu=1.0, bout=1.15, n2=4, mousse=.15, plat=.46, tb="ecorce_pin", ess="pin", nr=5, rac=2.4, r1=.2, monte=.05, tete=(1.2, 3), plan=.12, teinte=None):
    """L : (part du tronc, azimut, pente du depart, pente du bout, longueur, coussins)."""
    s = Arbre(ess, "cube_pin", g); s.mousse = mousse; s.tb, s.tf = tb, "cube_pin"; T = s.tronc([(0, -2.7, 0), (0, -.4, 0)]+axe[1:], r, r1, .85); T.r = T.r*(1+.35*np.exp(-np.maximum(0, T.p[:, 1])/(.9*r))); s.racines(r, nr, r*rac, .5)
    for t, az, e0, e1, l, k in L:
        i = T.i(t); b = s.pousse(T.p[i], unit(sph(az, e0)+T.dir(t)*.25), sph(az+s.R.uniform(-.35, .35), e1), l, min(T.r[i]*.62, .10+.045*l), .10, .30); S2 = s.rameaux(b, k, .42, l*.42, 1., monte, plan=plan, fin=.95, r=.6)
        s.bouquet(b.p[-1], bout*s.R.uniform(.90, 1.14)*(.92+.10*l), plat, .26); [s.bouquet(c.p[-1], feu*s.R.uniform(.78, 1.2)*(.92+.08*l), plat, .26) for c in S2]
    if tete:
        p = T.p[-1]; a0 = s.R.random()*6.28; s.bouquet(p, tete[0]*1.2, plat*1.2, .15)
        for i in range(tete[1]): a = a0+i*6.283/tete[1]+s.R.uniform(-.4, .4); b = s.pousse(T.p[T.i(.93)], sph(a, .5), sph(a, .15), tete[0]*s.R.uniform(.9, 1.35), .12, .08); s.bouquet(b.p[-1], tete[0]*s.R.uniform(.75, 1.02), plat, .12)
    return s.fini(nuage, .18)
PINS = {
    "pin_jeune": lambda: pin(71, [O, (.35, 1.1, .1), (.2, 2.3, .4), (.6, 3.4, .3)], .30, [(.42, .2, .3, .05, 1.8, 2), (.62, 3.4, .35, .1, 1.7, 2), (.8, 1.7, .4, .1, 1.3, 1)], .8, .9, tete=(.85, 2), nr=4),
    "pin_compact": lambda: pin(72, [O, (-.45, .7, .2), (-.5, 1.6, .7), (0, 2.5, .8)], .42, [(.35, 2.9, .2, 0, 2.2, 3), (.52, .3, .25, 0, 2.2, 3), (.72, 4.6, .3, .1, 1.7, 2)], .9, 1., tete=(1., 3), nr=5),
    "pin_adulte": lambda: pin(73, [O, (1., 1.5, .2), (1.2, 3.2, .8), (.2, 4.9, .8), (.3, 6.8, .2)], .72, [(.36, .1, .1, -.05, 3.7, 4), (.50, 3.2, .2, 0, 3.6, 4), (.64, 1.5, .25, .05, 2.9, 3), (.76, 4.6, .3, .05, 2.6, 3), (.86, .4, .4, .1, 2., 2)]),
    "pin_sinueux": lambda: pin(74, [O, (-1.1, 1.3, .3), (-2., 2.8, .1), (-1.4, 4.6, -.5), (-.1, 6., -.3), (.2, 7.6, .3)], .76, [(.30, 3.6, .1, -.1, 3.4, 4), (.44, .5, .15, -.05, 4.1, 4), (.58, 2.5, .2, 0, 3.2, 3), (.72, 5.2, .3, .05, 2.9, 3), (.84, 1.3, .35, .1, 2.3, 2)]),
    "pin_droit": lambda: pin(75, [O, (.2, 2., .2), (-.2, 4.2, .1), (.3, 6.5, -.2), (.1, 9., 0)], .70, [(.30, .9, .1, -.1, 3.3, 3), (.42, 3.9, .15, -.05, 3.4, 4), (.54, 2.2, .2, 0, 3., 3), (.65, 5.4, .25, 0, 2.8, 3), (.76, .3, .3, .05, 2.4, 2), (.87, 3.3, .4, .1, 1.9, 2)]),
    "pin_ouvert": lambda: pin(76, [O, (.6, 1.2, .1), (1.6, 2.3, .4), (1.7, 3.8, 1.), (1., 5.2, 1.2)], .84, [(.30, 3., .15, 0, 4.6, 5), (.48, .2, .1, -.05, 4.3, 5), (.62, 4.5, .25, .05, 3.5, 4), (.80, 1.8, .3, .1, 3., 3)], 1.05, 1.25, tete=(1.35, 3)),
    "pin_ancien": lambda: pin(77, [O, (1.4, 1.2, .1), (2.3, 2.9, .8), (1.3, 4.7, 1.5), (-.2, 6.3, 1.), (-.3, 8.2, .3)], 1.12, [(.26, 5.6, .05, -.1, 4.9, 5), (.38, 2.6, .1, -.05, 5.4, 6), (.50, .4, .15, 0, 4.6, 5), (.62, 4.0, .2, 0, 4.2, 4), (.74, 1.7, .3, .05, 3.6, 4), (.85, 5.3, .4, .1, 2.8, 3)], 1.1, 1.3, mousse=.4, tete=(1.4, 4), nr=7),
    "pin_plat": lambda: pin(78, [O, (-.7, 1., .2), (-1., 2.2, .8), (-.4, 3.4, 1.2)], .92, [(.42, .3, .15, 0, 5.2, 6), (.58, 3.4, .2, 0, 4.9, 5), (.74, 1.8, .25, .05, 4., 4), (.88, 5., .3, .05, 3.8, 4)], 1.1, 1.3, mousse=.3, tete=(1.2, 3), nr=6),
    # tordus par le vent (tout file vers +x) : pour le bord des falaises
    "pin_vent": lambda: pin(79, [O, (1.2, 1., .2), (2.9, 1.9, .1), (4.6, 3., .5), (6., 4.5, .4)], .74, [(.40, .5, .1, 0, 3., 3), (.55, -.6, .15, 0, 3.2, 3), (.70, .7, .2, .05, 2.9, 3), (.84, -.4, .3, .05, 2.4, 2)], 1., 1.15, tete=(1.1, 2), nr=6),
    "pin_falaise": lambda: pin(80, [O, (1., .3, .1), (2.5, -.1, .2), (4., .6, 0), (4.9, 2., .2)], .60, [(.45, -.7, .3, .1, 2.2, 2), (.62, .8, .2, 0, 2.4, 3), (.80, -.2, .2, 0, 2.3, 3)], .9, 1.05, tete=(1., 2), nr=6),
    "pin_drapeau": lambda: pin(81, [O, (.4, 1.6, 0), (1.2, 3.4, .2), (2.6, 5.2, .2), (4.2, 6.5, 0)], .70, [(.42, .3, .15, 0, 3.3, 3), (.55, -.4, .15, 0, 3.6, 4), (.68, .5, .2, 0, 3.3, 3), (.82, -.1, .2, .05, 3., 3)], 1., 1.15, tete=(1.1, 2), nr=5),
}
def parasol(g, axe, r, R_, n, feu=1.2):
    """Pin parasol : un long fut nu, des branches en baleines de parapluie, un dome plat dessous."""
    s = Arbre("pin", "cube_pin", g); s.tb, s.tf = "ecorce_pin", "cube_pin"; T = s.tronc([(0, -2.7, 0), (0, -.4, 0)]+axe[1:], r, r*.62); T.r = T.r*(1+.35*np.exp(-np.maximum(0, T.p[:, 1])/(.9*r))); s.racines(r, 5, r*2.2); p = T.p[-1]; s.bouquet(p, feu*1.15, .5, R_*.42+.35)
    for i in range(n):
        a = i*6.283/n+s.R.uniform(-.2, .2); l = R_*s.R.uniform(.85, 1.1); b = s.pousse(T.p[T.i(s.R.uniform(.86, 1))], sph(a, 1.), sph(a, .12), l*1.12, r*.42, .10, .12); S2 = s.rameaux(b, 4, .40, l*.42, .8, .35, plan=.25, fin=.9); s.bouquet(b.p[-1], feu*s.R.uniform(.8, 1.), .5, .2); [s.bouquet(c.p[-1], feu*s.R.uniform(.75, 1.05), .52, .25) for c in S2]
    return s.fini(nuage, .18)
PARASOLS = {"parasol": lambda: parasol(83, [O, (.2, 3., .1), (-.2, 6., .2), (.2, 8.6, 0)], .60, 4.4, 7), "parasol_penche": lambda: parasol(84, [O, (-.6, 2.2, .1), (-1.4, 4.7, .3), (-2.4, 6.8, .3)], .54, 3.7, 6, 1.1), "parasol_jeune": lambda: parasol(85, [O, (.15, 1.5, 0), (.4, 3.2, .2)], .34, 2.3, 5, .9), "parasol_grand": lambda: parasol(86, [O, (.4, 3.6, .2), (.1, 7.4, .4), (.6, 11., .1)], .76, 5.6, 8, 1.35)}
# ================================================================ les cypres : une flamme dense, des meches dressees, la pointe fine
def cypres(g, h, w, penche=0., ventre=.32, meche=.13, pied=.9, pointes=1):
    s = Arbre("cypres", "cube_cypres", g); s.tb, s.tf = "ecorce_cypres", "cube_cypres"; R = s.R; a = R.random()*6.28; ax = [(np.cos(a)*penche*(y/h)**2, y, np.sin(a)*penche*(y/h)**2) for y in np.linspace(-.4, h*.72, 7)]; T = s.tronc(ax, .15+h*.014, .08); s.racines(.2+h*.01, 4, .5)
    s.bouq = [(np.array((np.cos(a)*penche, h, np.sin(a)*penche)), w, 1), (np.zeros(3), w, 1)]; som = [(0., 0., h)]+[(R.uniform(-.4, .4)*w, R.uniform(-.4, .4)*w, h*R.uniform(.80, .9)) for _ in range(pointes-1)]
    def feu(s):
        x, y, z = s.gr; X, Z = np.meshgrid(x, z, indexing="ij"); cols = [(R.random()*6.28, R.uniform(0, 1), R.uniform(.6, 1.3)) for _ in range(9)]
        for j, yy in enumerate(y):
            if yy < pied: continue
            best = np.zeros(X.shape, bool); i_ = np.full(X.shape, 0)
            for px, pz, H_ in som:
                q = (yy-pied)/(H_-pied)
                if not 0 <= q <= 1.02: continue
                b = penche*(min(yy, h)/h)**2; k = min(1, yy/(h*.35)); dx, dz = X-np.cos(a)*b-px*k, Z-np.sin(a)*b-pz*k; th = np.arctan2(dz, dx); p = np.interp(q, (0, .05, .14, ventre, .55, .78, .93, 1.), (.55, .80, .95, 1., .84, .50, .20, .09))*w*(1 if (px, pz) == (0., 0.) else .66)
                n = np.floor((th+3.1416)/6.283*max(5, int(6.283*w/.5))).astype(int); ph = ((n*7919) % 97)/97.; dent = ((yy*.62+ph*3.1) % 1.); r = p*(1+meche*(.9-1.8*dent)*min(1, p*1.4)); m = np.hypot(dx, dz) < np.maximum(r, .24); best |= m; i_ = np.where(m, n*131+np.floor(yy*.62+ph*3.1).astype(int)*17, i_)
            s.M[:, j][best & (s.M[:, j] == 0)] = FEUILLE; s.cube[:, j][best] = i_[best]
    return s.fini(feu, .15)
CYPRES = {"cyp_jeune": lambda: cypres(91, 5.5, .72), "cyp_mince": lambda: cypres(92, 12, .95, .3), "cyp_adulte": lambda: cypres(93, 11, 1.25), "cyp_haut": lambda: cypres(94, 17.5, 1.5, .4, .28), "cyp_ventru": lambda: cypres(95, 12.5, 1.85, 0, .30, .15), "cyp_vent": lambda: cypres(96, 10, 1.15, 1.6), "cyp_double": lambda: cypres(97, 13.5, 1.5, .3, .30, .14, pointes=2), "cyp_geant": lambda: cypres(98, 22, 2.0, .6, .26, .14)}
# ================================================================ erables, figuiers, lauriers, chenes, buis, glycines
def erable(g, axe, r, L, tf, **k):
    k = {**dict(feu=(.95, .75), n2=5, n3=3, rap=.55, monte=.12, plat=.46, vrille=.5, ang=.9, mousse=.1), **k}; return cerisier(g, axe, r, L, ess="erable", tb="ecorce_erable", tf=tf, **k)
def erables(p, tf, d): return {p+"_jeune": lambda: erable(101+d, [O, (.1, .9, .1), (.2, 1.8, 0)], .22, tour_de(4, .6, 2.1, .75, .3, .5+d), tf, feu=(.8, .6), n2=4, n3=2), p+"_adulte": lambda: erable(102+d, [O, (-.2, 1.2, .1), (.1, 2.5, .2), (0, 3.5, .1)], .42, tour_de(6, .5, 3.4, .6, .15, 1.2+d), tf), p+"_double": lambda: erable(103+d, [O, (.1, .6, 0), (0, 1.2, .1)], .46, [(.5, .3+d, 1.05, .3, 4.1), (.7, 3.3+d, 1., .25, 4.), (.9, 1.8+d, .8, .2, 3.3), (1., 5.+d, .85, .25, 3.3)], tf), p+"_ancien": lambda: erable(104+d, [O, (.7, 1.3, .2), (.6, 2.8, .6), (.1, 4., .4)], .78, tour_de(7, .45, 4.9, .5, .08, .8+d), tf, feu=(1.1, .85), mousse=.35, nr=3)}
AUTRES = {**erables("era", "cube_erable", 0), **erables("erv", "cube_erable_vert", 10),
    "figuier": lambda: cerisier(121, [O, (.2, .7, .1), (.1, 1.4, .3)], .50, tour_de(6, .45, 3.3, .7, .35, .7), (1., .8), 4, 2, plat=.75, ess="figuier", tb="ecorce_figuier", tf="cube_figuier"), "figuier_vieux": lambda: cerisier(122, [O, (-.4, .9, .1), (-.5, 1.9, .4)], .80, tour_de(7, .4, 4.2, .6, .25, 1.9), (1.1, .9), 5, 2, plat=.72, ess="figuier", tb="ecorce_figuier", tf="cube_figuier", nr=3),
    "laurier": lambda: cerisier(123, [O, (0, .4, 0), (.1, .8, 0)], .30, tour_de(6, .3, 2.2, 1.1, .9, .3), (.8, .65), 4, 2, plat=.95, ess="figuier", tb="ecorce_figuier", tf="cube_laurier"), "laurier_haut": lambda: cerisier(124, [O, (.1, 1., 0), (0, 2.2, .1)], .32, tour_de(7, .35, 2.4, 1., .8, 1.6), (.85, .7), 4, 2, plat=1., ess="figuier", tb="ecorce_figuier", tf="cube_laurier"),
    "chene": lambda: cerisier(131, [O, (.2, 1.2, .1), (-.1, 2.4, .2)], .60, tour_de(6, .6, 3.4, .75, .4, .2), (1.15, .9), 4, 3, plat=.8, ess="figuier", tb="ecorce_chene", tf="cube_bosquet", mousse=.2), "chene_large": lambda: cerisier(132, [O, (-.4, 1.2, .2), (-.3, 2.5, .6), (.1, 3.6, .6)], .92, tour_de(7, .5, 5., .6, .25, 1.4), (1.35, 1.05), 5, 3, plat=.72, ess="figuier", tb="ecorce_chene", tf="cube_bosquet", mousse=.35, nr=3), "chene_vent": lambda: cerisier(133, [O, (.5, 1., 0), (1.3, 1.9, .2), (2.2, 2.6, .1)], .56, tour_de(6, .45, 3.1, .55, .25, .1, .4, 0.), (1.1, .85), 4, 3, plat=.68, ess="figuier", tb="ecorce_chene", tf="cube_bosquet", mousse=.2), "chene_jeune": lambda: cerisier(134, [O, (0, 1., .1), (.1, 1.9, 0)], .26, tour_de(5, .6, 1.9, .9, .6, 2.8), (.9, .7), 4, 2, plat=.85, ess="figuier", tb="ecorce_chene", tf="cube_bosquet")}
def grappes(s):
    """Glycine : un toit de feuilles, et des grappes mauves qui pendent dessous, larges en haut, un cube au bout."""
    for c, r, plat in s.bouq: cubes(s, c, r*.9, plat, 2, .26, 1.8, garde=.74)
    n = s.M.shape; f = s.M == FEUILLE; bas = f & ~np.roll(f, 1, 1); bas[:, 0] = False; c = np.argwhere(bas); c = c[s.R.permutation(len(c))]; pris = []
    for x, y, z in c:
        if len(pris) > 1.25*len(s.bouq)**.86: break
        if any(abs(x-a)+abs(z-b) < 4 for a, b in pris): continue
        pris.append((x, z)); L = int(s.R.uniform(2, 9)**1.0); d = s.R.integers(0, 2, 2)
        for j in range(L):
            q = j/L; e = [(0, 0), (1, 0), (0, 1), (1, 1)] if q < .55 else [(0, 0), (1, 0)] if q < .8 else [(0, 0)]; s.nc += j % 2
            for a, b in e:
                i = (x-a*(2*d[0]-1), y-1-j, z-b*(2*d[1]-1))
                if 0 <= i[0] < n[0] and 0 < i[1] and 0 <= i[2] < n[2] and s.M[i] == 0: s.M[i] = FLEUR; s.cube[i] = s.nc
def buis(g, n, r):
    """Un buisson rond, feuillu jusqu'au sol."""
    s = Arbre("figuier", "cube_laurier", g); s.tb, s.tf = "ecorce_chene", "cube_bosquet" if g % 2 else "cube_laurier"; s.tronc([(0, -1.6, 0), (0, .6, 0)], .16, .1)
    for i in range(n): a = i*2.4+s.R.random(); d = r*.9*np.sqrt(i/n); s.bouquet((np.cos(a)*d, r*(.55-.25*(i/n)), np.sin(a)*d), r*s.R.uniform(.62, .85), .85)
    return s.fini(fleuri)
AUTRES.update({"glycine": lambda: cerisier(141, [O, (.5, 1.2, .2), (-.1, 2.6, .5), (.3, 3.9, .3)], .72, tour_de(6, .62, 4., .5, .02, .4), (1.05, .85), 4, 3, .5, .05, 1.2, plat=.42, tf="cube_bosquet", mousse=.2, nr=3, taille=grappes), "glycine_large": lambda: cerisier(142, [O, (-.8, 1., .2), (-1.2, 2.3, .8), (-.4, 3.5, 1.)], .95, tour_de(7, .55, 5.2, .45, 0, 1.8), (1.15, .9), 5, 3, .5, .02, 1.4, plat=.40, tf="cube_bosquet", mousse=.3, nr=4, taille=grappes),
    "buis": lambda: buis(151, 4, .8), "buis_large": lambda: buis(152, 7, 1.15), "buis_haut": lambda: buis(153, 6, 1.35)})
TOUT = {**CERISIERS, **OLIVIERS, **PINS, **PARASOLS, **CYPRES, **AUTRES}
