"""Le geolier : le boss de la prison de l'ile d'automne. Capuche rouge, armure de plaques a pointes, clefs a la ceinture, un boulet au bout de sa chaine. Mesures prises sur la planche de reference.
L'unite : il en fait cent, du talon a la capuche ; il regarde z+, sa droite vers x-. Usage : python3 tools/vege/geolier.py [--vue] ; le dessin : client/GeolierRenderer."""
import json, os, struct, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import habitants as HB
from habitants import *
# ------------------------------------------------------------------ ses os
OSG = {"bassin": (None, (0, 50, 0)), "torse": ("bassin", (0, 54, 0)), "tete": ("torse", (0, 76, 0)), "bras_d": ("torse", (-22, 73, 0)), "bras_g": ("torse", (22, 73, 0)), "avant_d": ("bras_d", (-29, 60, 0)), "avant_g": ("bras_g", (29, 60, 0)),
       "cuisse_d": ("bassin", (-13, 48, 0)), "cuisse_g": ("bassin", (13, 48, 0)), "tibia_d": ("cuisse_d", (-17, 27, 0)), "tibia_g": ("cuisse_g", (17, 27, 0)), "pied_d": ("tibia_d", (-19.4, 9, -1)), "pied_g": ("tibia_g", (19.4, 9, -1)),
       "tablier_a": ("bassin", (0, 50, 11.5)), "tablier_b": ("tablier_a", (0, 32, 12)), "cape_a": ("torse", (0, 78, -14)), "cape_b": ("cape_a", (0, 58, -20)), "cape_c": ("cape_b", (0, 38.5, -19.6)), "cle_g": ("bassin", (9.8, 52, 12.6)), "cle_d": ("bassin", (-9.6, 52, 12.6))}
class Geant(Perso):
    def __init__(s, nom, os_=OSG, **p): s.OS = os_; super().__init__(nom, **p); s.res = 3.0
    def matrices(s, p):
        M = {}
        for n, (par, o) in s.OS.items():
            A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
            if par is None: M[n] = (A, o+(0, p.get("_y", 0), 0)-A@o)
            else: P, t = M[par]; M[n] = (P@A, P@(o-A@o)+t)
        return M
    def ombre_(s, ombre=.62):
        s.Q = [(o, np.asarray(p, float), k, np.nan_to_num(u)) for o, p, k, u in s.Q if np.isfinite(p).all()]; s.vu = s.creux(R=15., nr=48)
        for r, a in zip(s.R, s.vu): a = np.clip(deterre(a)*1.10, 0, 1); a = np.where(r.get("lueur", False), 1., a); r["fin"] = r["im"]*((1-ombre)+ombre*a)[..., None]*(1-.10*(1-a)[..., None]*np.array((0, .25, .15)))
# ------------------------------------------------------------------ les matieres : le fer forge, l'etoffe, le cuir, la peau. Le grain vient de la place du point dans l'espace : il passe d'une face a l'autre sans couture.
GR_ = np.random.default_rng(77).random((32, 32, 32))
def brume(X, e, g=0):
    """Un bruit doux dans l'espace, de taille e, entre -1 et 1."""
    p = np.asarray(X)/e+np.array((11.3, 5.7, 3.1))*(g+1); i = np.floor(p).astype(int); f = p-i; f = f*f*(3-2*f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o+GR_[(i[..., 0]+a) % 32, (i[..., 1]+b) % 32, (i[..., 2]+c) % 32]*(f[..., 0] if a else 1-f[..., 0])*(f[..., 1] if b else 1-f[..., 1])*(f[..., 2] if c else 1-f[..., 2])
    return o*2-1
def fer(c, bord=.42, rivets=True, rouille=.30, raies=1.):
    """Le fer forge : martele, raye, noirci dans les creux, un peu rouille, le fil des aretes use jusqu'au clair, un rivet aux coins des grandes plaques."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine); X = S.X; k = 1+.10*brume(X, 9.)+.09*brume(X, 3.2, 1)+.055*brume(X, 1.2, 2)+.03*(r.random(S.a.shape)-.5)+.12*(S.b/max(S.h, 1e-6)-.5)+r.uniform(-.05, .05)
        for _ in range(int(raies*(1+S.w*S.h/26))):   # des rayures, claires, avec leur ombre
            x0, y0, an, lo = r.uniform(-S.w/2, S.w/2), r.uniform(0, S.h), r.uniform(-.9, .9)+(1.57 if r.random() < .25 else 0), r.uniform(1.2, 5.); u = (S.a-x0)*np.cos(an)+(S.b-y0)*np.sin(an); v = -(S.a-x0)*np.sin(an)+(S.b-y0)*np.cos(an); t = np.abs(u) < lo/2; k = k+t*(.20*(np.abs(v) < .17)-.13*((v < -.17) & (v > -.5)))*(1-np.abs(u)/lo)
        k = k-.15*np.exp(-np.maximum(S.bd-1, 0)/3.2)*(.6+.4*brume(X, 2., 3))-.10*np.clip(1-S.b/max(S.h*.5, 1e-6), 0, 1)*(brume(X, 2.6, 4) > 0)
        o = base(S, c)*np.clip(k, .35, 1.5)[..., None]; m = np.clip((brume(X, 2.4, 5)+.5*brume(X, .9, 6)-.30)*1.5, 0, 1)*rouille*np.clip(1.3-S.b/max(S.h, 1e-6), .3, 1); o = melange(o, (116, 66, 48), m)
        if rivets and S.w > 7.4 and S.h > 4.4:
            for x in (-S.w/2+1.9, S.w/2-1.9):
                for y in ((1.8, S.h-1.8) if S.h > 7 else (S.h/2,)): d = np.hypot(S.a-x, S.b-y); q = ((S.b-y)+(x-S.a))*.5; o = np.where((d < 1.2)[..., None], o*.70, o); o = np.where((d < .88)[..., None], np.asarray(c)*(1.14+.40*np.clip(q, -.8, .8)+.05*brume(X, .8, 8))[..., None]+6, o)
        if bord: e = np.clip(1.4-S.bd, 0, 1)*(.62+.5*np.clip(brume(X, 1.5, 7)+.35, 0, 1)); o = o*(1+bord*e)[..., None]+(17*e)[..., None]
        return o
    return f
def drap(c, plis=.27, sens=(.40, .085, .40), bord=.13):
    """Une laine epaisse : de longs plis qui tombent, la trame, des poussieres, l'ourlet qui s'eclaircit."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine); X = S.X; p = brume(X*np.array(sens), 1., 1); q = brume(X*np.array(sens)*2.3, 1., 2); k = 1+plis*(1-2.6*np.abs(p))*.75+plis*.6*q+.06*brume(X, 5., 3)+.05*(r.random(S.a.shape)-.5); i, j = np.indices(S.a.shape); k = k*(1+.035*np.where((i+j) % 2, 1, -1)*np.where(i % 4 < 2, 1, .3))+.07*(S.b/max(S.h, 1e-6)-.5)
        k = k-.10*np.exp(-np.maximum(S.bd-1.2, 0)/2.2); o = base(S, c)*np.clip(k, .4, 1.5)[..., None]; o = melange(o, np.asarray(c)*.35+18, .30*np.clip(brume(X, 2.2, 5)-.25, 0, 1)); e = np.clip(1.3-S.bd, 0, 1); return o*(1+bord*e)[..., None]+(5*e)[..., None]
    return f
def chair(c, muscle=.13, barbe=0.):
    """La peau : des teintes qui fondent, le muscle qui accroche la lumiere au milieu, et s'il le faut une barbe de trois jours."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine); X = S.X; k = 1+.05*brume(X, 6., 1)+.035*brume(X, 1.8, 2)+.022*(r.random(S.a.shape)-.5)+muscle*(np.cos(np.clip(S.a/max(S.w/2, 1e-6), -1, 1)*1.5)-.62)+.05*(S.b/max(S.h, 1e-6)-.5); o = base(S, c)*k[..., None]; o = melange(o, (172, 84, 66), .18*np.clip(brume(X, 3., 4), 0, 1)); v = np.abs(brume(X*np.array((1., .45, 1.)), 4.2, 8)); o = o*(1-(.11 if muscle > .1 else .03)*np.clip(1-v/.05, 0, 1)+.05*np.clip(1-np.abs(v-.08)/.04, 0, 1)*(muscle > .1))[..., None]
        if barbe: o = melange(o, (70, 48, 42), barbe*(.62+.38*(r.random(S.a.shape) < .5))*np.clip(1.2-S.b/max(S.h, 1e-6)*.95, 0, 1)*(.7+.5*brume(X, 1.6, 5)))
        e = np.clip(1.2-S.bd, 0, 1); return o*(1+.06*e)[..., None]
    return f
def cuir_(c):
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine); X = S.X; k = 1+.11*brume(X, 4., 1)+.10*brume(X, 1.1, 2)+.05*(r.random(S.a.shape)-.5)-.10*np.exp(-np.maximum(S.bd-1, 0)/2.); o = base(S, c)*k[..., None]
        if S.h > 2.6 and S.w > 5: t = (np.abs(S.b-.72) < .17) | (np.abs(S.b-S.h+.72) < .17); o = np.where((t & ((S.a*1.15) % 1 < .58))[..., None], np.asarray(c)*1.5+14, o)   # la couture
        e = np.clip(1.3-S.bd, 0, 1)*(.6+.4*brume(X, 1.3, 4)); return o*(1+.34*e)[..., None]
    return f
ARM, ARM2, CLAIR_, PTE = V3(103, 86, 90), V3(78, 63, 68), V3(146, 124, 125), V3(184, 158, 157); RGE, RGE2, RGE3 = V3(192, 32, 43), V3(160, 25, 36), V3(126, 18, 29); PEAU_, PEAU2 = V3(203, 141, 108), V3(104, 76, 66); CUI, DOR, EMB = V3(112, 72, 58), V3(238, 154, 34), V3(236, 196, 156)
def dore(c): c = np.asarray(c, float); return lambda S: (lambda q, k: melange(base(S, c)*(k+.34*q)[..., None], (255, 236, 150), .35*q*(S.N[..., 1] > -.2)))(np.clip(1.5-S.bd, 0, 1), 1+.10*brume(S.X, 2.2, 1)+.07*brume(S.X, .8, 2)-.10*np.exp(-np.maximum(S.bd-1, 0)/1.6)+.10*(S.b/max(S.h, 1e-6)-.5))
def facette_(c): c = np.asarray(c, float); return lambda S: (lambda q: base(S, c)*(1+.10*brume(S.X, 2.4, 1)+.07*brume(S.X, .9, 2)+.14*(S.b/max(S.h, 1e-6)-.4)+.24*q)[..., None]+8*q[..., None])(np.clip(1.5-S.bd, 0, 1))
M1, M2, MC, MPI = fer(ARM), fer(ARM2, .28, False, .22, .7), fer(CLAIR_, .30, False, .16), facette_(PTE); MR, MR2, MR3 = drap(RGE), drap(RGE2), drap(RGE3, .14); MP, MPS, ML, MO = chair(PEAU_), chair(PEAU2, .05), cuir_(CUI), dore(DOR); tuile = lambda c, pas=3.6, joint=.78, bord=.42, var=.1, tache=.08: fer(c, bord, False, .20, .5); lisse = lambda c, bord=.35: drap(c, .05, bord=bord)
def brille(C, n0):   # ces images-la luisent : l'ombre des creux ne les touche pas
    for r in C.R[n0:]: r["lueur"] = True
# ------------------------------------------------------------------ les formes
COINS = dict(a=((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), r=((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), g=((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), d=((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), h=((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), b=((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)))
def hexa(C, p, mat, mats={}, sans="", res=None):
    """Un solide a huit coins ; p(x, y, z) rend le coin (-1 ou 1)."""
    for k, q in COINS.items(): k in sans or C.plan(*[p(*e) for e in q], mats.get(k, mat), res)
def bloc(C, c, d, mat, R=None, haut=(1, 1), dec=(0, 0), **k):
    """Un pave, ou un tronc de pyramide : haut = de combien son dessus est plus etroit, dec = de combien il est decale."""
    c, d = V3(*c), V3(*d)/2; R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R
    def p(x, y, z): a, b = (haut[0], haut[1]) if y > 0 else (1, 1); return c+R@V3(d[0]*x*a+(dec[0] if y > 0 else 0), d[1]*y, d[2]*z*b+(dec[1] if y > 0 else 0))
    hexa(C, p, mat, **k)
def vers(N, tour=0.):   # une rotation qui amene y sur N
    N = un(V3(*N)); u = un(np.cross(V3(0, 0, 1) if abs(N[2]) < .9 else V3(0, 1, 0), N)); w = np.cross(u, N); return np.stack([u, N, w], 1)@rot(0, tour, 0) if np.linalg.det(np.stack([u, N, w], 1)) > 0 else np.stack([-u, N, w], 1)@rot(0, tour, 0)
def pique(C, o, N, l, h, tour=0., m=None): R = vers(N, tour); e = h*.24; bloc(C, V3(*o)+R@V3(0, e/2-.3, 0), (l, e+.6, l), m or MPI, R, sans="bh", res=4.); bloc(C, V3(*o)+R@V3(0, e+(h-e)/2, 0), (l, h-e, l), m or MPI, R, (.07, .07), sans="b", res=4.)
def couche(C, c, d, mat, R=None, e=.7, k=.86, **q):   # une plaque posee en relief
    bloc(C, c, d, mat, R, (k, k) if 0 else (1, 1), **q)
def maillon(C, o, R, l=5.0, L=7.6, e=1.7, m=None):
    """Un maillon carre : quatre barres ; L le long de y."""
    m = m or tuile(V3(112, 92, 92), 2.6, .82, .40); R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; o = V3(*o); [bloc(C, o+R@V3(s*(l-e)/2, 0, 0), (e, L, e), m, R) for s in (-1, 1)]; [bloc(C, o+R@V3(0, s*(L-e)/2, 0), (l-2*e, e, e), m, R) for s in (-1, 1)]
def loques(C, x0, y1, bas, l, mat, z0, z1, e=1.0, pente=None, os=None):
    """Des bandes de tissu cote a cote, chacune s'arrete ou elle veut."""
    for i, b in enumerate(bas):
        x = x0+i*l; zz = lambda y: z0+(z1-z0)*(y1-y)/max(1e-6, y1-min(bas)); a, c = V3(x+l/2, (y1+b)/2, (zz(y1)+zz(b))/2+(.22 if i % 2 else 0)*np.sign(z0)), (l-.06, y1-b, e); bloc(C, a, c, mat[i % len(mat)] if isinstance(mat, (list, tuple)) else mat, (np.degrees(np.arctan2(zz(y1)-zz(b), y1-b)), 0, 0) if z0 != z1 else None)
# ------------------------------------------------------------------ le corps
def tete(C):
    C.os("tete"); z = 6.2
    # le visage : le front en deux pans, les yeux de braise, le nez, la machoire
    dy = 1.9; fr = chair(PEAU_*.80, .04); bloc(C, (0, 84+dy, 0), (10.8, 15, 2*z-1.6), MPS); bloc(C, (0, 90.2+dy, .2), (10.6, 2.6, 2*z-.4), fr)
    for s in (-1, 1):
        bloc(C, (s*2.75, 88.7+dy, z-.1), (5.6, 2.9, 2.2), fr, (0, 0, s*14), res=6.); bloc(C, (s*4.4, 85.5+dy, z-1.2), (2.6, 4.6, 1.8), chair(PEAU_*.68, .04)); n0 = len(C.R); bloc(C, (s*2.95, 86.3+dy, z-.55), (2.5, 1.3, .9), lambda S: base(S, (255, 196, 20))+np.array((0, 50, 70))*np.clip(1-np.hypot(S.a/.9, (S.b-S.h/2)/.5), 0, 1)[..., None], sans="r"); brille(C, n0); bloc(C, (s*3.0, 87.5+dy, z+.45), (4.6, .9, 1.5), uni((52, 34, 30)), (0, 0, s*14))
    bloc(C, (0, 86.4+dy, z+.25), (2.3, 5.4, 2.4), chair(PEAU_, .10), None, (.6, .6), (0, -.45), res=6.); bloc(C, (0, 81.0+dy, z-.4), (11.2, 6.2, 2.6), chair(PEAU_*.97, .08, .26), None, (.96, .9), res=6.); bloc(C, (0, 80.1+dy, z+.55), (5.2, 3.9, 1.9), chair(PEAU_, .06, .40), None, (.94, .9), (0, -.2), res=6.); [bloc(C, (s*4.1, 79.9+dy, z+.1), (2.8, 3.8, 1.9), chair(PEAU_*.95, .06, .46), res=6.) for s in (-1, 1)]; bloc(C, (0, 82.45+dy, z+.75), (4.9, .55, 1.0), uni((44, 26, 22))); bloc(C, (0, 81.75+dy, z+1.0), (3.6, .8, 1.2), chair(PEAU_*np.array((.88, .80, .80)), .05), (-8, 0, 0), (.9, .8), res=6.)
    for s in (-1, 1): bloc(C, (s*4.15, 84.3+dy, z-.25), (2.9, 2.5, 1.9), chair(PEAU_*.92, .05), (0, s*12, s*16), (.9, .55), res=6.); bloc(C, (s*2.95, 85.35+dy, z-.25), (3.1, .7, 1.0), chair(PEAU_*.60, .03), (0, 0, s*5), res=6.); bloc(C, (s*2.55, 82.35+dy, z+.55), (.5, .9, .9), chair(PEAU_*.62, .02), (0, 0, s*18), res=6.); bloc(C, (s*1.15, 84.25+dy, z+.7), (.9, 1.1, 1.6), chair(PEAU_*.92, .04), None, (.7, .7), res=6.)
    bloc(C, (0, 89.4+dy, z+.85), (.35, 1.5, .5), chair(PEAU_*.55, .02), res=6.); bloc(C, (0, 77.3+dy, z-.9), (10.6, 2.8, 2.2), chair(PEAU2, .04, .4))
    # la capuche : un toit qui descend vers l'avant, trois gradins de chaque cote, le fond noir
    T_ = [((5.2, 95.6, 11.0), (5.8, 92.2, 11.2)), ((5.0, 100.0, 3.2), (6.6, 92.2, 3.2)), ((5.0, 96.6, -9.4), (6.6, 88.0, -10.6))]
    for i in range(2): (a, b), (c, d) = T_[i], T_[i+1]; hexa(C, lambda x, y, z_: (lambda q: V3(x*q[0], *q[1:]))((a if y > 0 else b) if z_ > 0 else (c if y > 0 else d)), MR, sans="r" if i == 0 else "a")
    for s in (-1, 1):
        pan = lambda L: (lambda x, y, z_: V3(s*L[(x*s, y, z_)][0], *L[(x*s, y, z_)][1:]))
        # le pan de devant, biseaute ; puis les gradins, de plus en plus larges vers le bas
        A_ = {(-1, 1, 1): (4.8, 95.4, 10.8), (1, 1, 1): (5.9, 95.0, 10.3), (-1, 1, -1): (4.8, 98.0, -9.0), (1, 1, -1): (5.7, 95.8, -9.6), (-1, -1, 1): (6.6, 84.6, 9.6), (1, -1, 1): (9.6, 84.2, 7.8), (-1, -1, -1): (6.6, 84, -10.6), (1, -1, -1): (9.2, 84, -11.0)}; hexa(C, pan(A_), MR)
        bloc(C, (s*9.1, 84.4, 1.2), (3.4, 7.6, 13.6), MR, (0, s*4, s*13)); bloc(C, (s*9.0, 85.0, -8.2), (3.6, 8.4, 8.6), MR2, (4, -s*6, s*11)); bloc(C, (s*11.6, 79.4, 1.6), (4.2, 7.0, 13.2), MR, (0, s*5, s*17)); bloc(C, (s*11.2, 80.0, -8.6), (4.6, 8.0, 9.0), MR2, (4, -s*6, s*14)); bloc(C, (s*9.3, 78.6, 8.0), (4.6, 5.4, 4.6), MR, (-6, s*24, s*12))
    for i, (y, w, z_) in enumerate(((92.0, 12.6, -10.2), (85.8, 18.8, -11.6))): bloc(C, (0, y, z_), (w, 8.4, 3.2), MR2 if i else MR, (6+4*i, 0, 0), (.82, .9), (0, .5))
    noir = uni((30, 16, 20)); bloc(C, (0, 84.5, -6), (12.0, 14, 7), noir); [bloc(C, (s*6.5, 83.6, 1.0), (1.2, 12, 12), noir, (0, 0, s*3)) for s in (-1, 1)]; bloc(C, (0, 92.1, 2.6), (10.4, .8, 13), noir)
def col(C):
    """Le grand col de tissu, en blocs qui se chevauchent."""
    C.os("torse"); L = [(-36, 14.2, 76.4, 7.8, 5.0, 5), (-62, 15.4, 78.2, 7.6, 5.4, 4), (-90, 15.6, 79.2, 8.8, 6.0, 3), (-118, 15.6, 79.8, 9.0, 6.4, 0), (-148, 15.4, 80.6, 9.8, 6.6, 0), (180, 15.2, 81.0, 10.2, 6.8, 0)]
    for a, r, y, w, h, t in L:
        for s in ((1, -1) if a != 180 else (1,)): A = np.radians(a*s); bloc(C, (np.sin(A)*r*1.06, y, np.cos(A)*r*.84), (w, h, 4.8), MR if a != -64 else MR2, (-10, np.degrees(np.arctan2(np.sin(A)*1.0, np.cos(A)*1.2)), 0), (.96, .8))
    bloc(C, (0, 76.6, 11.8), (11.8, 4.6, 4.8), MR, (-8, 0, 0)); bloc(C, (.6, 74.6, 13.0), (7.8, 7.0, 3.6), MR, (-4, 0, 0)); bloc(C, (-8.8, 75.0, 12.2), (4.9, 4.6, 3.8), MR, (-6, -22, 14)); bloc(C, (9.8, 76.0, 12.0), (5.2, 3.8, 3.6), MR, (-6, 24, -10)); bloc(C, (-7.2, 78.4, 11.6), (6.0, 3.4, 3.8), MR, (-8, -16, 12)); bloc(C, (7.2, 78.4, 11.6), (6.4, 3.4, 3.8), MR, (-8, 16, -8))
def torse(C):
    C.os("torse"); bloc(C, (0, 65, -.4), (27.6, 23, 17.6), M2, None, (1.02, .96)); bloc(C, (0, 71.4, .6), (26.4, 8.6, 19.0), M2); bloc(C, (0, 69.6, 9.2), (22.0, 7.0, 2.6), M2)
    for s in (-1, 1): bloc(C, (s*10.6, 70.2, 9.8), (5.0, 9.0, 2.6), M1); bloc(C, (s*9.4, 63.4, 9.3), (11.0, 5.8, 3.6), M1, (0, s*7, 0), (.98, .8)); bloc(C, (s*14.6, 63.2, 0), (3.0, 6.2, 18), M1, None, (.8, .96)); bloc(C, (s*13.6, 57.6, 0), (2.4, 3.0, 17), M2)
    bloc(C, (0, 63.0, 9.8), (8.4, 4.6, 2.4), M1); bloc(C, (0, 59.0, 9.0), (22, 3.0, 2.2), M2); bloc(C, (0, 64, -9.2), (24, 20, 2.4), M2)
    # la chaine de poitrine
    mc = tuile(V3(132, 112, 116), 2.6, .84, .40, .06, .05); P = [(-11.0, 69.0, 8), (-8.2, 66.3, 58), (-4.6, 64.3, 62), (0, 63.4, 90), (4.6, 64.3, -62), (8.2, 66.3, -58), (11.0, 69.0, -8)]
    for i, (x, y, a) in enumerate(P): maillon(C, (x, y, 11.7+.35*(i % 2)), rot(0, 0, a) if i % 2 == 0 else rot(0, 0, a)@rot(0, 50, 0), 3.9, 6.2, 1.25, mc)
    # la ceinture d'armure et celle de cuir
def bassin(C):
    C.os("bassin"); bloc(C, (0, 55.9, 0), (29.4, 2.9, 20.8), M1, None, (.97, .96)); bloc(C, (0, 53.0, .1), (30.6, 3.5, 21.8), ML); [bloc(C, (s*9.6, 53.0, 11.1), (1.9, 4.1, 1.4), ML) for s in (-1, 1)]; bloc(C, (0, 48, -.2), (26, 8, 17), M2)
    o = (0, 53.6, 12.0); [bloc(C, (o[0]+x, o[1]+y, o[2]), d, MO) for x, y, d in ((-3.3, 0, (1.7, 8.2, 1.7)), (3.3, 0, (1.7, 8.2, 1.7)), (0, 3.3, (4.9, 1.6, 1.7)), (0, -3.3, (4.9, 1.6, 1.7)), (-1.9, 0, (1.3, 1.1, 1.3)), (1.9, 0, (1.3, 1.1, 1.3)))]; bloc(C, (0, 53.6, 11.6), (5, 5.2, .7), cuir_(V3(74, 46, 38)))
    for s in (-1, 1): bloc(C, (s*14.6, 48.4, 0), (4.4, 6.4, 19), M1, (0, 0, s*8), (.8, .96))
    bloc(C, (0, 46.6, -9.6), (22, 9, 2.6), M1, (-6, 0, 0))
def pauldron(C, s):
    """L'epauliere : le gros bloc penche, ses plaques, ses pointes, et deux lames dessous."""
    C.os("bras_g" if s > 0 else "bras_d"); R = rot(0, 0, -s*15); o = V3(s*25.6, 76.2, 0); q = lambda x, y, z: o+R@V3(s*x, y, z)
    bloc(C, q(-.2, 0, 0), (17.4, 10.6, 21), M1, R, (.90, .88)); bloc(C, q(-.6, 1.5, 0), (7.6, 9.6, 22.6), M1, R, (.96, .9)); bloc(C, q(7.2, .6, 3.4), (4.6, 7.0, 8.4), M1, R, (.86, .9)); bloc(C, q(7.0, .2, -5.6), (4.2, 6.8, 8.0), M1, R, (.86, .9)); bloc(C, q(-5.6, 3.0, 3.6), (5.0, 6.0, 12), M1, R); bloc(C, q(-.5, -1.6, 10.6), (7.2, 7.2, 1.8), M1, R)
    bloc(C, q(2.0, -6.4, 0), (17.0, 5.2, 20), M1, rot(0, 0, -s*18), (1.02, 1.0)); bloc(C, q(9.0, -6.8, 0), (4.0, 5.0, 15), M1, rot(0, 0, -s*24)); bloc(C, q(3.6, -9.8, 0), (11.6, 3.6, 16), M2, rot(0, 0, -s*20)); bloc(C, q(5.2, -10.2, 3.0), (7.0, 3.4, 11.6), M1, rot(0, 0, -s*20))
    for x, y, z, N, l, h in ((5.6, 4.9, 2.4, (.35, 1, .1), 5.0, 5.0), (-.6, 6.1, -5.0, (0, 1, -.15), 5.0, 4.6), (-.4, 5.6, 6.6, (-.05, 1, .45), 5.2, 4.2), (9.4, 1.2, 3.0, (1, .25, .1), 4.4, 4.2), (9.0, .6, -6.0, (1, .2, -.2), 4.0, 3.8), (5.0, 4.6, -8.0, (.4, 1, -.5), 4.2, 3.8), (-.6, .6, 11.4, (0, .15, 1), 4.6, 3.0), (-.6, .8, -11.0, (0, .2, -1), 4.6, 3.0)): pique(C, q(x, y, z), R@V3(s*N[0], *N[1:]), l, h, 8*s)
def muscle(C, c, L, h, R):
    """Un membre a huit pans ; L : (hauteur de 0 a 1, largeur, profondeur)."""
    a = np.radians(np.arange(8)*45-157.5); e = 1/np.cos(np.pi/8); P = np.array([[V3(*c)+R@V3(w/2*np.sign(np.sin(t))*min(1, abs(np.sin(t))*e*1.0), (f-.5)*h, d/2*np.sign(np.cos(t))*min(1, abs(np.cos(t))*e)) for t in a] for f, w, d in L]); C.nappe(P, MP, True, 4.)
def bras(C, s):
    C.os("bras_g" if s > 0 else "bras_d"); R = rot(0, 0, s*15 if 0 else -s*(-17)); muscle(C, (s*27.6, 65.0, 0), ((0, 9.6, 10.4), (.34, 11.6, 12.4), (.7, 11.2, 12.0), (1, 9.8, 10.6)), 15.5, rot(0, 0, s*17)); pauldron(C, s); C.os("avant_g" if s > 0 else "avant_d")
    R = rot(0, 0, s*14); o = V3(s*32.6, 52.6, .4); q = lambda x, y, z: o+R@V3(s*x, y, z); muscle(C, q(0, 7.0, 0), ((0, 9.4, 10.2), (1, 10.4, 11.2)), 5, R); bloc(C, q(0, 0, 0), (15.4, 13.4, 17.6), M1, R, (1.05, 1.05)); bloc(C, q(.2, 5.9, 0), (17.2, 3.2, 19.6), M1, R, (.96, .96)); bloc(C, q(-.2, -5.9, 0), (15.0, 2.6, 17.4), M2, R)
    bloc(C, q(1.8, -1.2, 9.4), (6.4, 4.0, 2.0), MC, R, (.94, .8)); bloc(C, q(8.3, -1.0, 0), (1.9, 4.4, 6.6), MC, R, (.8, .94)); bloc(C, q(1.4, -1.0, -9.4), (6.2, 4.0, 2.0), MC, R, (.94, .8))
    # le poing : le dos de la main, quatre doigts plies, le pouce
    R2 = rot(0, 0, s*5); m = V3(s*34.4, 40.6, .8); w = lambda x, y, z: m+R2@V3(s*x, y, z); bloc(C, w(.8, .6, 0), (10.4, 9.6, 12.4), MP, R2, (1.02, 1.0)); [bloc(C, w(-4.9, -1.6+.1*i, -4.4+i*3.0), (3.6, 6.2, 2.8), MP, R2) for i in range(4)]; bloc(C, w(-4.0, 2.6, 5.6), (4.8, 3.2, 3.8), MP, rot(0, 0, s*18)); bloc(C, w(.4, -4.4, 0), (9.4, 1.6, 11.6), MP, R2)
def jambe(C, s):
    l = "g" if s > 0 else "d"; C.os("cuisse_"+l); bloc(C, (s*15.6, 37.0, 0), (14.6, 24, 16.4), M2, rot(0, 0, s*9)); R = rot(0, 0, s*8)
    bloc(C, (s*16.0, 45.4, .2), (15.0, 9.2, 20.4), M1, R, (.92, .9)); bloc(C, (s*15.2, 44.4, 9.9), (8.8, 7.8, 2.6), M1, rot(-5, 0, s*8)); bloc(C, (s*22.2, 44.0, 0), (3.4, 7.4, 12.6), M1, rot(0, 0, s*12)); bloc(C, (s*16.8, 37.4, .2), (16.6, 8.2, 21.2), M1, rot(0, 0, s*7), (.94, .93)); bloc(C, (s*16.4, 36.8, 10.4), (9.4, 6.4, 2.0), M1, rot(-5, 0, s*7))
    C.os("tibia_"+l); bloc(C, (s*18.0, 18.6, -.4), (14.8, 20, 16), M2, rot(0, 0, s*6)); bloc(C, (s*17.3, 27.6, .2), (17.8, 6.0, 20.0), M1, rot(0, 0, s*5), (.95, .94)); bloc(C, (s*17.2, 27.8, 10.0), (9.0, 5.0, 2.4), M1, rot(0, 0, s*5), (.9, .7)); bloc(C, (s*17.9, 21.4, 7.8), (11.6, 6.4, 1.8), M2, rot(0, 0, s*6)); bloc(C, (s*18.9, 14.4, .0), (18.6, 6.4, 20.4), M1, rot(0, 0, s*4), (.94, .93)); bloc(C, (s*18.9, 14.8, 10.3), (9.4, 5.2, 2.4), M1, rot(0, 0, s*4), (.9, .7))
    C.os("pied_"+l); bloc(C, (s*19.7, 3.4, 2.2), (19.2, 6.8, 25.6), M1, (0, s*3, 0), (.98, .98)); bloc(C, (s*19.6, 9.0, .6), (18.2, 5.0, 22.2), M1, (0, s*3, 0), (.82, .74), (0, -2.6)); bloc(C, (s*19.6, 7.6, 11.6), (10.4, 3.2, 6.8), M1, (16, s*3, 0), (.9, .8))
def roue_(C, o, r, m, e=.5, R=None):
    """La roue du port, en relief leger : une jante octogonale et huit rayons."""
    o = V3(*o); n = 8
    for i in range(n): a = i*np.pi/4; bloc(C, o+(np.sin(a)*r*.70*.96, np.cos(a)*r*.70*.96, 0), (r*.62, .85, e), m, (0, 0, -np.degrees(a)), sans="r"); bloc(C, o+(np.sin(a+np.pi/8*0)*r*.52, np.cos(a)*r*.52, .02), (.72, r*.98, e), m, (0, 0, -np.degrees(a)), sans="r")
    bloc(C, o+(0, 0, .05), (2.0, 2.0, e), m, (0, 0, 22.5), sans="r")
def tablier(C):
    me = lisse(EMB, .10); C.os("tablier_a"); loques(C, -6.6, 50.4, (31.6,)*7, 1.886, [MR2, MR, MR2, MR, MR, MR2, MR], 12.2, 12.9, 1.1); roue_(C, (0, 38.4, 13.35), 5.5, me, .5)
    C.os("tablier_b"); loques(C, -6.6, 32.4, (25.4, 22.0, 26.0, 19.0, 15.0, 22.6, 18.0), 1.886, [MR2, MR, MR3, MR, MR2, MR, MR2], 12.9, 13.1, 1.1); loques(C, -7.6, 32.0, (22.0, 24.6, 20.4, 23.0), 1.9, MR3, 11.6, 11.6, .9); loques(C, 2.2, 32.0, (21, 24, 20.6), 1.9, MR3, 11.6, 11.6, .9)
def cles(C):
    mf = tuile(V3(138, 112, 104), 2.4, .86, .36, .06); C.os("cle_g"); maillon(C, (9.8, 52.6, 13.0), rot(0, 90, 0), 3.4, 5.4, 1.1, mf); maillon(C, (9.8, 49.4, 13.2), None, 3.0, 4.6, 1.0, mf); o = V3(9.8, 43.6, 13.6)
    [bloc(C, o+V3(x, y, 0), d, MO) for x, y, d in ((-2.9, .2, (2.1, 5.6, 1.9)), (2.9, .2, (2.1, 5.6, 1.9)), (0, 3.2, (5.4, 1.9, 1.9)), (0, -2.9, (5.4, 2.0, 1.9)), (0, -4.5, (3.8, 1.6, 2.1)), (0, -10.6, (2.2, 11.4, 1.8)), (-2.3, -12.0, (2.6, 1.5, 1.6)), (-2.3, -15.2, (2.8, 1.7, 1.6)), (-3.3, -13.9, (1.1, 1.2, 1.6)), (0, -16.2, (2.5, 1.2, 1.9)))]
    C.os("cle_d"); maillon(C, (-9.6, 52.6, 13.0), rot(0, 90, 0), 3.4, 5.4, 1.1, mf); maillon(C, (-9.6, 49.2, 13.2), None, 3.0, 4.6, 1.0, mf); o = V3(-9.6, 46.2, 13.5); [bloc(C, o+V3(x, y, 0), d, mf) for x, y, d in ((0, .4, (4.8, 1.3, 1.5)), (-1.8, -.9, (1.4, 1.6, 1.5)), (1.8, -.9, (1.4, 1.6, 1.5)), (0, -1.7, (2.4, 1.3, 1.6)), (.3, -5.6, (1.6, 7.0, 1.4)))]; [bloc(C, o+V3(x, y, .05), d, MO) for x, y, d in ((-1.0, -6.4, (2.4, 1.3, 1.5)), (-1.0, -9.2, (2.6, 1.5, 1.5)), (-2.0, -7.8, (1.0, 1.6, 1.5)), (.4, -9.3, (1.8, 1.4, 1.5)))]
def cape(C):
    """La cape : la pelerine en blocs, puis les longues bandes dechirees, serrees comme une seule etoffe."""
    r = [drap(c, .20, bord=.07) for c in (RGE*.95, RGE*.90, RGE2*1.02)]; f = drap(RGE3, .15, bord=.05); C.os("cape_a")
    for x, w, y, h, z in ((-13.4, 7.0, 77.4, 9.0, -16.2), (-8.0, 5.2, 76.0, 11.4, -17.2), (-2.6, 6.2, 78.0, 9.6, -17.0), (3.4, 7.2, 75.2, 14.0, -17.8), (9.0, 5.4, 77.0, 10.4, -17.0), (13.9, 6.4, 78.4, 8.2, -16.0)): bloc(C, (x, y, z), (w, h, 3.6), MR, (16, -x*1.1, 0), (.98, .8))
    k = (0, 1, 2, 0, 1, 0, 2, 1, 0, 1, 2); X = lambda n, w: [(-n*w/2+i*w, i) for i in range(n)]
    loques(C, -17.3, 74.5, (57.5,)*9, 3.84, [r[i] for i in k[:9]], -16.2, -20.0, 1.5); C.os("cape_b")
    loques(C, -17.3, 58.3, (47.4, 44.6, 38, 38, 38, 38, 38, 42.4, 49.0), 3.84, [r[i] for i in k[:9]], -19.95, -19.6, 1.45); loques(C, -16.4, 58.0, (52, 46, 50, 41, 45, 39, 43, 47, 51), 3.6, f, -18.2, -17.8, .9)
    C.os("cape_c"); loques(C, -9.62, 38.6, (34.2, 29.6, 31.8, 24.5, 28.0), 3.84, [r[i] for i in k[2:7]], -19.6, -17.4, 1.4); loques(C, -5.4, 38.4, (33, 29, 31), 3.6, f, -17.8, -16.4, .9)
def geolier():
    C = Geant("geolier"); tete(C); torse(C); col(C); bassin(C); [(bras(C, s), jambe(C, s)) for s in (-1, 1)]; tablier(C); cles(C); cape(C); return C
# ------------------------------------------------------------------ le boulet et sa chaine : des modeles a part, leur milieu en 0
SEUL = {"corps": (None, (0, 0, 0))}
def braise(c):
    """Le fer rouge : une croute sombre, le feu qui court dans ses fentes et monte aux aretes."""
    def f(S):
        X = S.X; v = np.abs(brume(X, 4.6, 1)+.45*brume(X, 1.9, 2)); k = np.clip(1-v/.24, 0, 1)**1.5+.45*np.clip(brume(X, 5., 3), 0, 1)+.55*np.clip(1.7-S.bd, 0, 1)*(.5+.5*brume(X, 2., 4)); k = np.clip(k, 0, 1)[..., None]
        return np.where(k < .5, np.asarray(c)*(1+.14*brume(X, 1.2, 5))[..., None]*(1-2*k)+V3(214, 62, 18)*2*k, V3(214, 62, 18)*(2-2*k)+V3(255, 206, 92)*(2*k-1))
    return f
def boulet(l=25., feu=False):
    C = Geant("boulet", SEUL); C.os("corps"); h = l/2; mb = braise((74, 36, 34)) if feu else fer(V3(112, 95, 101), .46, True, .34, 1.6); mp = (lambda S: melange(base(S, (255, 176, 74)), (196, 52, 20), np.clip(S.b/max(S.h, 1e-6), 0, 1))) if feu else None; bloc(C, (0, 0, 0), (l, l, l), mb); pas = .31*l
    for ax in range(3):
        for s in (-1, 1):
            N = np.zeros(3); N[ax] = s; u, v = np.roll(np.eye(3)[0], ax+1), np.roll(np.eye(3)[0], ax+2)
            for a, b in ((0, 1), (1, .05), (0, -1), (-1, -.05)) if ax != 1 else ((1, 1), (1, -1), (-1, 1), (-1, -1)): pique(C, N*h+u*a*pas+v*b*pas, N, 5.6, 4.6, 0, mp)
    # l'anneau du dessus
    ma = tuile(V3(112, 92, 92), 2.6, .82, .40); bloc(C, (0, h+.7, 0), (6.6, 1.6, 6.6), ma); maillon(C, (0, h+4.0, 0), None, 6.0, 6.6, 1.9, ma); return C
def un_maillon(): C = Geant("maillon", SEUL); C.os("corps"); maillon(C, (0, 0, 0), None, 5.4, 8.0, 1.75); return C
# ------------------------------------------------------------------ l'apercu
def image(L, W=700, H=800, az=0., el=5., cible=(0, 48, 0), fov=20., ht=118., ss=2, sol=0.):
    """L = [(perso fini, place)], dans la lumiere du jeu."""
    HT = max(p.atlas.shape[0] for p, _ in L); w = max(p.atlas.shape[1] for p, _ in L); A = np.zeros((HT, w*len(L), 4), np.uint8); q, uv, no = [], [], []
    for i, (p, d) in enumerate(L):
        a = p.atlas; A[:a.shape[0], w*i:w*i+a.shape[1]] = a
        for o, P, u in p.quads: P = (p.monde(o, P) if callable(getattr(d, "__call__", None)) is False else d(p.monde(o, P)))+(0 if callable(d) else V3(*d)); q.append(P); uv.append(u+(w*i, 0)); no.append(un(np.cross(P[1]-P[0], P[2]-P[0])+np.cross(P[2]-P[0], P[3]-P[0])))
    q, uv, no = [np.ascontiguousarray(np.array(v, np.float32)) for v in (q, uv, no)]; a, e = np.radians((az, el)); D = ht/2/np.tan(np.radians(fov/2)); c = V3(*cible); o = c+D*V3(-np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); cam = np.array([*o, *c], np.float32); out = np.zeros((H, W, 3), np.uint8); A = np.ascontiguousarray(A)
    lib().rendu(g_(q), g_(uv), g_(no), ctypes.c_long(len(q)), g_(A), A.shape[1], A.shape[0], g_(cam), W, H, ctypes.c_float(fov), ss, ctypes.c_float(sol), g_(out)); return Image.fromarray(out)
def chaine_(a, b, n, sag=6.):   # les places des maillons entre deux points
    a, b = V3(*a), V3(*b); t = np.linspace(0, 1, n*2+1)[1::2]; P = a+(b-a)*t[:, None]-V3(0, 1, 0)*(4*sag*t*(1-t))[:, None]; T = un(np.gradient(np.r_[[a], P, [b]], axis=0)[1:-1]); return [(p, vers(d)@rot(0, 90*(i % 2), 0)) for i, (p, d) in enumerate(zip(P, T))]
def scene(C, B, M, boule_=(-52, 13.2, 6), poignet=(-41.4, 54.5, 2)):
    L = [(C, (0, 0, 0)), (B, boule_)]
    for p, R in chaine_(poignet, V3(*boule_)+(0, 19, 0), 6, 2.5): L.append((M, (lambda p, R: lambda P: P@R.T+p)(p, R)))
    return L
# ------------------------------------------------------------------ les poses : trois angles par os ; _y, de combien le bassin monte ; vise, combien le bras droit puis le gauche se tendent vers le boulet
ECH = .052
LEV, CHU = {"bras_d": (-20, 0, -8), "bras_g": (-20, 0, 8)}, None
POSES = {"debout": {},
    "garde": {"_y": -2.6, "torse": (9, -9, 0), "tete": (-7, 9, 0), "cuisse_d": (-16, 0, -2), "tibia_d": (20, 0, 0), "pied_d": (-4, 0, 2), "cuisse_g": (-24, 0, 2), "tibia_g": (30, 0, 0), "pied_g": (-6, 0, -2), "bras_d": (4, 0, -6), "avant_d": (-16, 0, 0), "bras_g": (-26, 0, 6), "avant_g": (-52, 0, -14), "tablier_a": (-10, 0, 0)},
    "chute": {"_y": 2, "torse": (-14, 0, 0), "tete": (16, 0, 0), "bras_d": (-30, 0, -96), "avant_d": (-20, 0, -30), "bras_g": (-30, 0, 96), "avant_g": (-20, 0, 30), "cuisse_d": (-46, 0, -8), "tibia_d": (70, 0, 0), "cuisse_g": (-22, 0, 8), "tibia_g": (58, 0, 0), "pied_d": (20, 0, 0), "pied_g": (26, 0, 0), "cape_a": (64, 0, 0), "cape_b": (26, 0, 0), "cape_c": (18, 0, 0), "tablier_a": (-70, 0, 0), "tablier_b": (-20, 0, 0)},
    "atterrit": {"_y": -17, "bassin": (12, 0, 0), "torse": (40, 0, 0), "tete": (10, 0, 0), "cuisse_d": (-84, 0, -6), "tibia_d": (96, 0, 0), "pied_d": (-24, 0, 0), "cuisse_g": (-28, 0, 6), "tibia_g": (92, 0, 0), "pied_g": (-10, 0, 0), "bras_d": (-34, 0, -30), "avant_d": (-10, 0, 0), "bras_g": (-44, 0, 4), "avant_g": (10, 0, 0), "cape_a": (22, 0, 0), "tablier_a": (-50, 0, 0)},
    "empoigne": {"_y": -6, "torse": (20, -24, 6), "tete": (4, -24, 0), "cuisse_d": (-30, 0, -3), "tibia_d": (40, 0, 0), "pied_d": (-10, 0, 0), "cuisse_g": (-26, 0, 3), "tibia_g": (38, 0, 0), "pied_g": (-12, 0, 0), "bras_d": (6, 0, -18), "bras_g": (-30, 0, 10), "avant_g": (-40, 0, 0), "vise": (.8, 0, 0), "tablier_a": (-14, 0, 0)},
    "rugit": {"_y": -3, "torse": (-20, 0, 0), "tete": (-22, 0, 0), "cuisse_d": (-12, 0, -6), "tibia_d": (20, 0, 0), "cuisse_g": (-12, 0, 6), "tibia_g": (20, 0, 0), "bras_d": (14, 0, -46), "avant_d": (-46, 0, -20), "bras_g": (14, 0, 46), "avant_g": (-46, 0, 20), "cape_a": (24, 0, 0)},
    "arme_balai": {"_y": -6, "bassin": (4, 0, 0), "torse": (16, -18, 4), "tete": (-10, 50, 0), "cuisse_d": (-34, 0, -4), "tibia_d": (46, 0, 0), "pied_d": (-14, 0, 0), "cuisse_g": (-30, 0, 4), "tibia_g": (44, 0, 0), "pied_g": (-14, 0, 0), "vise": (1, .75, 0), "tablier_a": (-18, 0, 0)},
    "tourne": {"_y": -4, "bassin": (-4, 0, 4), "torse": (-10, -6, 8), "tete": (6, -14, 0), "cuisse_d": (-22, 0, -7), "tibia_d": (34, 0, 0), "pied_d": (-10, 0, 0), "cuisse_g": (-16, 0, 10), "tibia_g": (26, 0, 0), "pied_g": (-10, 0, 0), "bras_g": (-20, 0, 76), "avant_g": (-24, 0, 10), "vise": (1, 0, 0), "cape_a": (44, 0, 0), "cape_b": (16, 0, 0), "tablier_a": (-26, 0, 8)},
    "leve": {"_y": -3, "torse": (-12, -26, 0), "tete": (6, 20, 0), "cuisse_d": (-10, 0, 0), "tibia_d": (26, 0, 0), "pied_d": (-6, 0, 0), "cuisse_g": (-22, 0, 0), "tibia_g": (20, 0, 0), "vise": (1, .8, 0), "cape_a": (12, 0, 0)},
    "leve_haut": {"_y": 1.5, "bassin": (-6, 0, 0), "torse": (-20, 0, 0), "tete": (18, 0, 0), "cuisse_d": (10, 0, -2), "tibia_d": (8, 0, 0), "pied_d": (14, 0, 0), "cuisse_g": (-14, 0, 2), "tibia_g": (14, 0, 0), "pied_g": (6, 0, 0), "vise": (1, 1, 0), "cape_a": (26, 0, 0), "tablier_a": (4, 0, 0)},
    "abat": {"_y": -11, "bassin": (16, 0, 0), "torse": (38, 0, 0), "tete": (-34, 0, 0), "cuisse_d": (18, 0, -3), "tibia_d": (34, 0, 0), "pied_d": (10, 0, 0), "cuisse_g": (-66, 0, 3), "tibia_g": (58, 0, 0), "pied_g": (-8, 0, 0), "vise": (1, 1, 0), "cape_a": (34, 0, 0), "cape_b": (8, 0, 0), "tablier_a": (-40, 0, 0)},
    "tire": {"_y": -9, "bassin": (-14, 0, 0), "torse": (-6, 0, 0), "tete": (10, 0, 0), "cuisse_d": (-16, 0, -4), "tibia_d": (46, 0, 0), "pied_d": (-14, 0, 0), "cuisse_g": (-44, 0, 4), "tibia_g": (40, 0, 0), "pied_g": (14, 0, 0), "vise": (.9, .9, 0), "cape_a": (20, 0, 0), "tablier_a": (-10, 0, 0)},
    "arme": {"_y": -4, "torse": (-8, -48, 0), "tete": (2, 46, 0), "cuisse_d": (4, 0, -4), "tibia_d": (26, 0, 0), "cuisse_g": (-30, 0, 2), "tibia_g": (22, 0, 0), "pied_g": (4, 0, 0), "bras_g": (-56, 0, 30), "avant_g": (-20, 0, 0), "vise": (1, 0, 0), "cape_a": (10, 0, 0)},
    "lance": {"_y": -8, "bassin": (8, 0, 0), "torse": (24, 38, 0), "tete": (-20, -34, 0), "cuisse_d": (16, 0, -4), "tibia_d": (30, 0, 0), "pied_d": (12, 0, 0), "cuisse_g": (-54, 0, 2), "tibia_g": (50, 0, 0), "pied_g": (-6, 0, 0), "bras_g": (34, 0, 30), "avant_g": (-50, 0, 0), "vise": (1, 0, 0), "cape_a": (36, 0, 0), "cape_b": (10, 0, 0), "tablier_a": (-34, 0, 0)},
    "tient": {"_y": -6, "torse": (8, 12, 0), "tete": (-8, -10, 0), "cuisse_d": (4, 0, -5), "tibia_d": (30, 0, 0), "cuisse_g": (-40, 0, 3), "tibia_g": (40, 0, 0), "pied_g": (-4, 0, 0), "bras_g": (-30, 0, 20), "avant_g": (-60, 0, 0), "vise": (1, 0, 0), "cape_a": (14, 0, 0), "tablier_a": (-22, 0, 0)},
    "hale": {"_y": -8, "bassin": (-10, 0, 0), "torse": (-10, -16, 0), "tete": (12, 14, 0), "cuisse_d": (-8, 0, -4), "tibia_d": (44, 0, 0), "pied_d": (-16, 0, 0), "cuisse_g": (-44, 0, 3), "tibia_g": (36, 0, 0), "pied_g": (16, 0, 0), "vise": (.9, .9, 0), "cape_a": (20, 0, 0)},
    "poing_arme": {"_y": -5, "torse": (4, 44, 0), "tete": (-4, -42, 0), "cuisse_d": (-28, 0, -3), "tibia_d": (36, 0, 0), "pied_d": (-8, 0, 0), "cuisse_g": (6, 0, 4), "tibia_g": (24, 0, 0), "bras_g": (34, 0, 44), "avant_g": (-96, 0, 0), "bras_d": (-34, 0, -10), "avant_d": (-50, 0, 0), "cape_a": (10, 0, 0)},
    "poing": {"_y": -7, "bassin": (6, 0, 0), "torse": (18, -52, 0), "tete": (-14, 46, 0), "cuisse_d": (12, 0, -4), "tibia_d": (26, 0, 0), "pied_d": (8, 0, 0), "cuisse_g": (-48, 0, 2), "tibia_g": (44, 0, 0), "pied_g": (-4, 0, 0), "bras_g": (-92, 0, -14), "avant_g": (-8, 0, -14), "bras_d": (30, 0, -16), "avant_d": (-20, 0, 0), "cape_a": (34, 0, 0), "tablier_a": (-30, 0, 0)},
    "cage_leve": {"_y": -1, "torse": (-12, 24, 0), "tete": (4, -18, 0), "cuisse_d": (-10, 0, -3), "tibia_d": (16, 0, 0), "cuisse_g": (-52, 0, 3), "tibia_g": (70, 0, 0), "pied_g": (10, 0, 0), "bras_g": (-160, 0, 14), "avant_g": (-20, 0, 0), "tablier_a": (-30, 0, 0), "cape_a": (12, 0, 0)},
    "cage_ferme": {"_y": -6, "torse": (22, -18, 0), "tete": (-16, 14, 0), "cuisse_d": (-10, 0, -3), "tibia_d": (40, 0, 0), "pied_d": (-10, 0, 0), "cuisse_g": (-40, 0, 3), "tibia_g": (48, 0, 0), "pied_g": (-8, 0, 0), "bras_g": (-74, 0, -6), "avant_g": (-30, 0, 0), "tablier_a": (-26, 0, 0), "cape_a": (20, 0, 0)},
    "genou": {"_y": -19, "bassin": (8, 0, 0), "torse": (26, 0, 4), "tete": (24, 0, -6), "cuisse_d": (2, 0, -4), "tibia_d": (86, 0, 0), "pied_d": (30, 0, 0), "cuisse_g": (-88, 0, 6), "tibia_g": (80, 0, 0), "bras_g": (-26, 0, 2), "avant_g": (-24, 0, 0), "bras_d": (-30, 0, -6), "avant_d": (-6, 0, 0), "tablier_a": (-46, 0, 0), "cape_a": (6, 0, 0)},
    "chancelle": {"_y": -3, "bassin": (-8, 0, 0), "torse": (-16, 20, -8), "tete": (-14, 10, 0), "cuisse_d": (-10, 0, -4), "tibia_d": (26, 0, 0), "cuisse_g": (-30, 0, 4), "tibia_g": (30, 0, 0), "bras_g": (-50, 0, 40), "avant_g": (-50, 0, 0), "bras_d": (20, 0, -30), "avant_d": (-30, 0, 0), "cape_a": (22, 0, 0)},
    "genoux": {"_y": -20, "bassin": (-4, 0, 0), "torse": (16, 0, 0), "tete": (30, 0, 0), "cuisse_d": (4, 0, -3), "tibia_d": (88, 0, 0), "pied_d": (36, 0, 0), "cuisse_g": (4, 0, 3), "tibia_g": (88, 0, 0), "pied_g": (36, 0, 0), "bras_d": (-8, 0, -4), "bras_g": (-8, 0, 4), "tablier_a": (4, 0, 0), "cape_a": (4, 0, 0)},
    "couche": {"_y": -37, "bassin": (84, 0, 0), "torse": (4, 0, 0), "tete": (-16, 34, 0), "cuisse_d": (2, 0, -8), "tibia_d": (4, 0, 0), "pied_d": (40, 0, 0), "cuisse_g": (-2, 0, 8), "tibia_g": (10, 0, 0), "pied_g": (40, 0, 0), "bras_d": (-148, 0, -16), "avant_d": (-10, 0, 0), "bras_g": (-120, 0, 30), "avant_g": (-34, 0, 0), "cape_a": (2, 0, 0), "cape_b": (-4, 0, 0), "tablier_a": (4, 0, 0)}}
GESTES = {"arrive": [[0, "chute"], [35, "chute"], [38, "atterrit"], [50, "atterrit"], [62, "empoigne"], [70, "empoigne"], [76, "rugit"], [90, "rugit"], [100, "garde"]], "balai": [[0, "garde"], [9, "arme_balai"], [12, "arme_balai"], [17, "tourne"], [33, "tourne"], [46, "garde"]], "massue": [[0, "garde"], [9, "leve"], [18, "leve_haut"], [24, "abat"], [32, "abat"], [40, "tire"], [45, "abat"], [52, "tire"], [62, "garde"]],
    "lancer": [[0, "garde"], [10, "arme"], [15, "lance"], [22, "lance"], [30, "tient"], [80, "tient"]], "happe": [[0, "tient"], [5, "hale"], [60, "hale"]], "poing": [[0, "garde"], [8, "poing_arme"], [11, "poing"], [17, "poing"], [26, "garde"]], "tourbillon": [[0, "garde"], [11, "arme_balai"], [18, "tourne"], [88, "tourne"], [96, "arme_balai"]],
    "cage": [[0, "garde"], [7, "cage_leve"], [11, "cage_ferme"], [17, "cage_ferme"], [27, "leve"], [38, "leve_haut"], [46, "abat"], [54, "abat"], [62, "tire"], [66, "abat"], [72, "tire"], [82, "garde"]], "rage": [[0, "garde"], [9, "leve"], [15, "leve_haut"], [20, "abat"], [27, "abat"], [34, "rugit"], [56, "rugit"], [68, "garde"]],
    "lasse": [[0, "chancelle"], [8, "genou"], [60, "genou"], [76, "garde"]], "mort": [[0, "chancelle"], [12, "chancelle"], [26, "genoux"], [44, "genoux"], [58, "couche"], [200, "couche"]]}
# ------------------------------------------------------------------ le boulet, autour de lui : (instant, angle en degres, 0 devant et 90 a sa gauche, distance, hauteur), en blocs ; et de combien il tourne sur lui-meme
SOL = .69
BOULET = {"balai": [[0, -100, 2.7, SOL], [6, -132, 3.2, SOL], [12, -138, 3.7, SOL], [15, -108, 4.5, .8], [18, -36, 5.5, .9], [26, 160, 5.9, 1.], [31, 262, 5.4, .9], [36, 268, 3.9, SOL], [46, 262, 2.9, SOL]], "massue": [[0, -100, 2.7, SOL], [7, -150, 2.8, 1.], [12, -180, 2.8, 3.4], [16, -180, 1.5, 6.5], [19, -180, -.3, 7.4]],
    "lancer": [[0, -100, 2.7, SOL], [6, -140, 3.2, 1.3], [11, -176, 3., 3.6], [14, -180, -1.2, 5.]], "tourbillon": [[0, -100, 2.7, SOL], [12, -138, 3.5, SOL], [18, -60, 4.5, 1.1], [26, 120, 5.2, 1.7], [84, 1920, 5.2, 1.7], [92, 2070, 4.4, SOL]], "cage": [[0, -100, 2.7, SOL], [16, -110, 2.7, SOL], [24, -150, 2.8, 1.], [30, -180, 2.8, 3.4], [36, -180, 1.5, 6.5], [40, -180, -.3, 7.4]], "rage": [[0, -100, 2.7, SOL], [7, -150, 2.8, 1.], [12, -180, 2.4, 4.6], [16, -180, -.3, 7.2], [20, -8, 3.3, SOL], [60, -8, 3.3, SOL]]}
TOUR = {"balai": [[0, 0], [9, -46], [12, -48], [15, -18], [18, 54], [26, 250], [31, 352], [35, 360]], "tourbillon": [[0, 0], [12, -48], [18, 30], [26, 210], [84, 2010], [92, 2160]]}
def geste(n, t):
    L = GESTES[n]; i = next((i for i in range(1, len(L)) if t < L[i][0]), None); a = b = POSES[L[-1][1]]; f = 0
    if i: a, b = POSES[L[i-1][1]], POSES[L[i][1]]; f = (t-L[i-1][0])/(L[i][0]-L[i-1][0]); f = f*f*(3-2*f)
    z = lambda p, k: np.asarray(p.get(k, 0. if k == "_y" else (0, 0, 0)), float); return {k: z(a, k)*(1-f)+z(b, k)*f for k in {*a, *b}}
def table(L, t): L = np.array(L, float); return [np.interp(t, L[:, 0], L[:, k]) for k in range(1, L.shape[1])]
def ou_boulet(n, t, d=6.):   # en unites, dans son repere
    k = {"massue": (19, 24), "cage": (40, 46)}.get(n); a, r, y = table(BOULET[n], t) if n in BOULET else (-95, 2.75, SOL)
    if k and t > k[0]: u = min(1, (t-k[0])/(k[1]-k[0])); a, r, y = 0, .3+(d-.3)*u, 7.4-(7.4-SOL)*u*u
    if n == "lancer" and t > 14: a, r, y = 0, 1.2+(t-14)*1.35, max(SOL+.1, 5-(t-14)*1.1)
    a = np.radians(a); return V3(np.sin(a)*r, y, np.cos(a)*r)/ECH
def poser(C, p, b):
    """Met le corps dans cette pose, ses bras tendus vers le boulet ; rend d'ou part la chaine."""
    M = {}; vi = p.get("vise", (0, 0, 0))
    for n, (par, o) in C.OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: M[n] = (A, o+(0, float(p.get("_y", 0)), 0)-A@o); continue
        P, t = M[par]; w = float(vi[0 if n.endswith("_d") else 1]) if n[:-2] in ("bras", "avant") else 0
        if w > 0:
            from scipy.spatial.transform import Rotation as Q, Slerp; B = np.eye(3)
            if n[:-2] == "bras": f = V3(*C.OS["avant"+n[-2:]][1])+(V3(-5.4 if n[-1] == "d" else 5.4, -19.4, .8)); d0 = un(f-o); d1 = un(P.T@(V3(*b)-(P@o+t))); v = np.cross(d0, d1); s_ = np.linalg.norm(v); B = Q.from_rotvec(v/max(s_, 1e-9)*np.arctan2(s_, d0@d1)).as_matrix()
            A = Slerp([0, 1], Q.from_matrix(np.stack([A, B])))(w).as_matrix()
        M[n] = (P@A, P@(o-A@o)+t)
    C.M = M; R, t = M["avant_d"]; w = float(vi[0]); return R@(V3(-41.4, 54.5, 2)*(1-w)+V3(-35.6, 40.6, .8)*w)+t
def film(C, B, M, L, W=300, H=300, az=-35, n=6, ht=190, chemin="/tmp/a/geof.png"):
    """Une planche : L = [(geste, instant)]."""
    S = Image.new("RGB", (W*n, H*((len(L)+n-1)//n)))
    for i, (g, t) in enumerate(L):
        p = geste(g, t); b = ou_boulet(g, t); tr = table(TOUR[g], t)[0] if g in TOUR else 0; p = {**p, "bassin": np.add(p.get("bassin", (0, 0, 0)), (0, tr, 0))}; d = poser(C, p, b); h = un(d-b); w = min(1, float(p.get("vise", (0, 0, 0))[0])); up = un(V3(0, 1, 0)*(1-w)+h*w+(0, 1e-3, 0)); Rb = vers(up); X = [(C, (0, 0, 0)), (B, (lambda Rb, b: lambda P: P@Rb.T+b)(Rb, b))]
        top = b+Rb@V3(0, 19, 0); nn = max(2, int(round(np.linalg.norm(d-top)/6.2))); X += [(M, (lambda q, R: lambda P: P@R.T+q)(q, R)) for q, R in chaine_(d, top, nn, 3*(1-w))]; im = image(X, W, H, az, 8, (0, 62, 20), ht=ht); ImageDraw.Draw(im).text((4, 2), f"{g} {t}", (0, 0, 0)); S.paste(im, (W*(i % n), H*(i//n)))
    S.save(chemin)
# ------------------------------------------------------------------ l'ecriture : un .bin (les os, leurs facettes, celles qui luisent a part), l'image, les poses
RES_ = "src/main/resources/"; AS = RES_+"assets/onepiecemod/"
def ecrit(C, nom):
    W, H = C.atlas.shape[1], C.atlas.shape[0]; n = list(C.OS); o = bytearray(struct.pack(">b", len(n))); total = 0
    for b in n:
        par, piv = C.OS[b]; pv = V3(*piv); d = pv-(V3(*C.OS[par][1]) if par else 0); L = []
        for (os_, P, uv), q in zip(C.quads, C.Q):
            if os_ != b or not np.isfinite(P).all(): continue
            N = np.cross(P[1]-P[0], P[2]-P[0])+np.cross(P[2]-P[0], P[3]-P[0]); np.linalg.norm(N) > 1e-4 and L.append((not C.R[q[2]].get("lueur", False), P-pv, np.nan_to_num(uv), un(N)))
        L.sort(key=lambda q: not q[0]); o += struct.pack(">b3f2H", n.index(par) if par else -1, *d, len(L), sum(not q[0] for q in L)); total += len(L)
        for _, P, uv, N in L:
            for v, t in zip(P, uv): o += struct.pack(">3h2H", *np.clip(np.rint(v*256), -32767, 32767).astype(int), *np.clip(np.rint(t/(W, H)*65535), 0, 65535).astype(int))
            o += struct.pack(">3b", *np.rint(N*127).astype(int))
    open(AS+f"maillages/{nom}.bin", "wb").write(o); print(nom, total, "facettes", W, H, len(o)//1024, "Ko")
def image_(C, nom):
    """255 teintes : d'abord celles de l'or et des yeux (peu de points, mais c'est elles qu'on regarde), puis le reste."""
    p = AS+f"textures/entity/{nom}.png"; a = C.atlas[..., :3]; f = a.astype(int).reshape(-1, 3); vif = (f[:, 0]-f[:, 2] > 78) & (f[:, 1]-f[:, 2] > 42); pal = lambda q, n: np.array(Image.fromarray(q.astype(np.uint8)[None]).quantize(n, method=0, dither=0).getpalette()[:n*3]).reshape(-1, 3) if len(q) else np.zeros((0, 3), int)
    from scipy.spatial import cKDTree; L = np.concatenate([pal(f[vif], 48), pal(f[~vif], 206)]); i = cKDTree(L).query(f)[1]; im = Image.fromarray(i.reshape(a.shape[:2]).astype(np.uint8), "P"); im.putpalette(L.astype(np.uint8).tobytes()); im.save(p, optimize=True); print(nom, os.path.getsize(p)//1024, "Ko, ecart", round(float(np.abs(L[i]-f).mean()), 2))
def ecrire():
    C, B, F_, M = geolier(), boulet(), boulet(feu=True), un_maillon(); [x.ombre_(.62 if x is not F_ else .2) for x in (C, B, F_, M)]; [x.range_(1024 if x is C else 256) for x in (C, B, F_, M)]; assert B.atlas.shape == F_.atlas.shape
    ecrit(C, "geolier"); ecrit(B, "boulet"); ecrit(M, "maillon"); image_(C, "geolier"); image_(B, "boulet"); image_(F_, "boulet_braise"); image_(M, "maillon"); n = list(OSG)+["vise"]
    json.dump(dict(os=[dict(nom=k, parent=(OSG[k][0] or "") if k in OSG else "", o=[0, 0, 0], images=[]) for k in n], poses={k: {b: round(v*16, 2) if b == "_y" else [round(float(x), 2) for x in v] for b, v in p.items()} for k, p in POSES.items()}, gestes=GESTES, boulet=BOULET, tour=TOUR), open(AS+"maillages/geolier.json", "w"), separators=(",", ":"))
if __name__ == "__main__" and len(sys.argv) == 1: ecrire()
if __name__ == "__main__" and "--film" in sys.argv:
    C, B, M = geolier(), boulet(), un_maillon()
    for x in (C, B, M):
        for r in x.R: r["fin"] = r["im"]
    [x.range_(1024 if x is C else 512) for x in (C, B, M)]; film(C, B, M, [("lasse", 76), ("arrive", 20), ("arrive", 40), ("arrive", 66), ("arrive", 82), ("balai", 11), ("balai", 18), ("balai", 23), ("massue", 11), ("massue", 18), ("massue", 24), ("massue", 40), ("lancer", 10), ("lancer", 15), ("lancer", 20), ("happe", 20), ("poing", 8), ("poing", 12), ("tourbillon", 40), ("cage", 7), ("cage", 12), ("lasse", 30), ("mort", 35), ("mort", 90)])
if __name__ == "__main__" and "--vue" in sys.argv:
    C, B, M = geolier(), boulet(), un_maillon(); [x.ombre_() for x in (C, B, M)]; [x.range_(1024 if x is C else 512) for x in (C, B, M)]; print("facettes", len(C.Q), len(B.Q), len(M.Q), "atlas", C.atlas.shape, B.atlas.shape); L = scene(C, B, M); S = Image.new("RGB", (2400, 760)); [S.paste(image(L, 600, 760, a, 5., (x, 47, 0), ht=112), (600*i, 0)) for i, (a, x) in enumerate(((0, -14), (-28, -14), (-90, 0), (180, -14)))]; S.save("/tmp/a/geo.png"); image(L, 900, 900, 0, 4, (0, 84, 0), ht=34).save("/tmp/a/geo2.png")
