"""Le titan de la mine : le boss de la mine d'or de l'ile d'automne. Un geant de roche violette, une couronne et des grappes de cristaux d'or, un coeur ardent dans la poitrine, une pioche plus haute que lui. Mesures prises sur les planches du joueur.
L'unite : il en fait quatre-vingt-dix, du sol au front ; il regarde z+, sa droite vers x-. Usage : python3 tools/vege/minier.py [--vue] ; les gestes : minier_gestes.py ; le dessin : client/MinierRenderer."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from geolier import *
import geolier as GE
A24 = 24.
def le_bras(s, d, x=0., z=0.):   # un point du bras : d, la distance a l'epaule le long du bras ; x, vers le dehors
    return V3(s*18, 73, 0)+rot(0, 0, s*A24)@V3(s*x, -d, z)
P_ = lambda s, d, x=0., z=0.: tuple(float(v) for v in le_bras(s, d, x, z))
OSC = {"bassin": (None, (0, 44, 0)), "torse": ("bassin", (0, 49, 0)), "tete": ("torse", (0, 75, 2)), "pagne": ("bassin", (0, 47, 8)), "yeux": ("tete", (0, 85, 8)), "coeur": ("torse", (0, 60, 12)),
       **{k+"_"+l: v for l, s in (("d", -1), ("g", 1)) for k, v in {"bras": ("torse", P_(s, 0)), "avant": ("bras_"+l, P_(s, 18)), "main": ("avant_"+l, P_(s, 35)), "doigts": ("main_"+l, P_(s, 47.4, 4.4)), "bouts": ("doigts_"+l, P_(s, 55.2, 4.4)), "pouce": ("main_"+l, P_(s, 38.5, -3.5, 8.6)),
          "cuisse": ("bassin", (s*10.5, 43, 0)), "tibia": ("cuisse_"+l, (s*15.5, 24.5, 0)), "pied": ("tibia_"+l, (s*17.6, 10, -1))}.items()}, "pioche": ("main_g", P_(1, 43.4, -4.8, 0))}
# ------------------------------------------------------------------ la roche et l'or
def roche(c, arete=.72, use=1.):
    """Une roche taillee : des plaques de teinte a peine differentes, un grain, des eclats, des fentes fines, et les aretes usees jusqu'au clair. Pas de quadrillage."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine+5); X = S.X; k = 1+.10*brume(X, 8.)+.10*brume(X, 3.1, 1)+.06*brume(X, 1.2, 2)+.05*(r.random(S.a.shape)-.5)+.16*(S.b/max(S.h, 1e-6)-.5)
        for _ in range(int(5+S.w*S.h/9)):   # des carreaux de teinte, poses n'importe ou, jamais alignes
            x, y, l, h = r.uniform(-S.w/2, S.w/2), r.uniform(0, S.h), r.uniform(.4, 2.0), r.uniform(.4, 1.8); k = k+np.where((np.abs(S.a-x) < l) & (np.abs(S.b-y) < h), r.uniform(-.10, .09), 0)
        o = base(S, c)*np.clip(k, .5, 1.5)[..., None]
        for _ in range(int(r.random() < .22)):   # une fente
            x, y, t = r.uniform(-S.w*.4, S.w*.4), r.uniform(.15, .85)*S.h, r.uniform(0, 3.14); u = (S.a-x)*np.cos(t)+(S.b-y)*np.sin(t); v = -(S.a-x)*np.sin(t)+(S.b-y)*np.cos(t)+.5*brume(X, 1.7, 8); L = r.uniform(1.5, 4.5); m = (np.abs(v) < .17) & (np.abs(u) < L); o[m] = o[m]*.82; m = (np.abs(v-.3) < .14) & (np.abs(u) < L); o[m] = o[m]*1.06
        e = np.clip((1.02-S.bd)/.62, 0, 1)*(.60+.55*np.clip(brume(X, 1.9, 6)+.45, 0, 1))*arete; haut = np.clip(S.b/max(S.h, 1e-6)*1.25-.05, .35, 1); return melange(o, c*.50+V3(128, 106, 104), np.clip(e*haut*use, 0, .92))
    return f
TUILES = np.array(Image.open("src/main/resources/assets/onepiecemod/textures/block/ville/or_poli.png").convert("RGB")).astype(float).reshape(4, 16, 4, 16, 3).transpose(0, 2, 1, 3, 4)
JOUR_ = un(V3(.36, .82, .44))
def or_(biais=0., cle=None):
    """Le meme or que celui de la mine : on prend ses facettes polies dans la meme planche (or_poli), le rang selon la lumiere qu'elles recoivent."""
    def f(S):
        r = np.random.default_rng(S.graine+(cle or 0)); N = un(S.N.reshape(-1, 3).mean(0)); t = N@JOUR_-biais+.20*(r.random()-.5); g = 0 if t > .74 else 1 if t > .22 else 1+int(r.random() < .45) if t > -.12 else 2+int(r.random() < .3); T = TUILES[g, int(r.integers(4))]; T = T[:, ::-1] if r.random() < .5 else T
        u = np.clip(S.a/max(S.w, 1e-6)+.5, 0, .999); v = np.clip(1-S.b/max(S.h, 1e-6), 0, .999); d = S.h-S.b; e = min(.16*S.h, .7); v = np.clip(np.where(d < e, d/e*.155, .16+.84*(d-e)/max(S.h-e, 1e-6)), 0, .999); o = T[(v*16).astype(int), (u*16).astype(int)]   # l'arete vive garde son epaisseur, quelle que soit la longueur
        return o*(1., .97, .92, .88)[g]
    return f
ROC, ROC2, ROC3, ROSE, NOIRE = roche((112, 86, 91)), roche((88, 66, 72)), roche((138, 108, 111)), roche((166, 129, 125)), roche((48, 35, 41), .36); CADRE = roche((158, 113, 105), .8)
def feu_(S):   # le coeur : des carreaux de lumiere, blancs au milieu
    d = np.maximum(np.abs(np.floor(S.a/.9)*.9+.45), np.abs(np.floor((S.b-S.h/2)/.9)*.9+.45)); k = np.clip(1-d/(S.w*.56)+.10*(np.random.default_rng(3).random(S.a.shape) > 2), 0, 1); P = np.array([(196, 84, 8), (236, 128, 10), (255, 176, 20), (255, 214, 48), (255, 240, 110), (255, 250, 190)], float); return np.stack([np.interp(k, np.linspace(0, .92, 6), P[:, i]) for i in range(3)], -1)
def reflet_(S): k = np.clip(S.b/max(S.h, 1e-6), 0, 1)[..., None]; return V3(168, 74, 14)*(1-k)+V3(238, 146, 30)*k
# ------------------------------------------------------------------ les formes
def octo(C, c, d, R=None, mat=None, cx=3., cz=3., haut=(1, 1), dec=(0, 0), sans="", matb=None, bas=(1, 1)):
    """Un pave aux quatre aretes debout coupees. haut, bas : de combien ses bouts sont plus etroits."""
    c, (w, h, p) = V3(*c), d; R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; mat = mat or ROC; w, p = w/2, p/2; T = [(-w+cx, p), (w-cx, p), (w, p-cz), (w, -p+cz), (w-cx, -p), (-w+cx, -p), (-w, -p+cz), (-w, p-cz)]
    q = lambda i, y: c+R@V3(T[i % 8][0]*(haut if y > 0 else bas)[0]+(dec[0] if y > 0 else 0), y*h/2, T[i % 8][1]*(haut if y > 0 else bas)[1]+(dec[1] if y > 0 else 0))
    for i in range(8): str(i) in sans or C.plan(q(i, -1), q(i+1, -1), q(i+1, 1), q(i, 1), mat)
    for y, k in ((1, "h"), (-1, "b")):
        if k in sans: continue
        L = [(7, 0, 1, 2), (6, 7, 2, 3), (5, 6, 3, 4)]
        for a, b, e, f in L: P = [q(a, y), q(f, y), q(e, y), q(b, y)] if y > 0 else [q(b, y), q(e, y), q(f, y), q(a, y)]; C.plan(*P, matb or mat)
def bise(C, c, d, R=None, mat=None, cx=3., cz=3., b=1.1, k=None, **q):
    """Un octo dont les bords du haut et du bas sont abattus : trois etages."""
    R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; c, (w, h, p) = V3(*c), d; u = R@V3(0, 1, 0); f = ((w-2*b)/w, (p-2*b)/p); octo(C, c, (w, h-2*b, p), R, mat, cx, cz, sans="hb", **q); octo(C, c+u*(h/2-b/2), (w, b, p), R, k or ROC3, cx, cz, haut=f, sans="b", matb=mat); octo(C, c-u*(h/2-b/2), (w, b, p), R, ROC2, cx, cz, bas=f, sans="h")
def cristal(C, o, N, l, h, tour=0., pente=.16, p=None, biais=0.):
    """Une aiguille d'or a quatre pans, le bout taille en biais."""
    R = vers(N, tour); p = p or l; o = V3(*o); n0 = len(C.R)
    hexa(C, lambda x, y, z: o+R@(V3(x*l/2*.86, h*(1+pente*(-z*.7+x*.3)), z*p/2*.86) if y > 0 else V3(x*l/2, -1.2, z*p/2)), or_(biais), sans="b"); brille(C, n0)
def orfevre(C, c, d, R=None, haut=(.88, .88), **k): n0 = len(C.R); bloc(C, c, d, or_(), R, haut, **k); brille(C, n0)
# ------------------------------------------------------------------ le corps
def tete(C):
    C.os("tete"); H = lambda px, py, z: V3((px-458)/32.7, 74+(920-py)/32.7, z)
    def b(x0, y0, x1, y1, z0, z1, m, R=None, **k): p, q = H(x0, y1, z0), H(x1, y0, z1); bloc(C, (p+q)/2, q-p, m, R, **k)
    octo(C, (0, 82.6, .6), (15.0, 16.6, 15.4), None, NOIRE, 3.2, 3.2, haut=(.92, .9)); octo(C, (0, 76.0, 1.4), (12.4, 6.0, 13.0), None, NOIRE, 3, 3)   # le crane, la machoire
    for s in (-1, 1):
        bloc(C, (s*3.95, 87.95, 8.6), (4.6, 4.0, 4.4), ROC, (0, s*7, 0), (.97, .9), (0, -.3)); bloc(C, (s*7.0, 87.0, 3.2), (2.2, 5.0, 9.0), ROC2, (0, s*4, 0), (.9, .92))   # l'arcade, la tempe
        C.os("yeux"); n0 = len(C.R); bloc(C, (s*3.25, 84.95, 8.05), (3.0, 1.35, 1.0), lambda S: V3(255, 150, 16)+(V3(255, 232, 96)-V3(255, 150, 16))*np.clip(1.5-np.maximum(np.abs(S.a)/1.05, np.abs(S.b-S.h/2)/.48), 0, 1)[..., None], (0, 0, s*3)); brille(C, n0); C.os("tete"); bloc(C, (s*3.25, 84.95, 7.6), (3.6, 1.9, 1.2), NOIRE)
        bloc(C, (s*3.3, 82.6, 7.5), (3.6, 2.6, 2.6), ROC2); bloc(C, (s*5.9, 83.6, 7.0), (1.6, 4.8, 2.4), NOIRE)   # la pommette
        bloc(C, (s*8.0, 82.0, 1.6), (3.0, 7.6, 10.2), ROC, (0, s*6, -s*9), (.9, .94)); bloc(C, (s*7.2, 80.6, -5.2), (3.4, 7.4, 5.0), ROC2, (0, -s*8, -s*6))   # la joue de pierre, comme une jugulaire
        bloc(C, (s*5.15, 79.3, 8.2), (2.9, 4.4, 4.4), ROC3, (0, s*20, s*4), (.94, .92)); bloc(C, (s*3.7, 79.7, 10.0), (1.75, 4.2, 3.0), ROSE, (0, s*4, 0), (.94, .9))   # la barbe : ses deux pans
        bloc(C, (s*3.6, 75.6, 8.6), (1.9, 3.6, 2.6), ROC)
    bloc(C, (0, 90.5, 7.0), (4.4, 3.6, 6.2), ROC2, None, (.94, .8), (0, -.5)); bloc(C, (.1, 88.0, 9.6), (3.9, 4.0, 4.6), ROC3, None, (.95, .88), (0, -.3)); bloc(C, (0, 92.0, 1.0), (7.4, 1.8, 10.6), ROC2, None, (.86, .86)); bloc(C, (0, 90.6, -1.6), (12.8, 2.4, 12.2), ROC2, None, (.92, .9))
    bloc(C, (.35, 84.2, 9.4), (3.0, 4.2, 3.4), ROC3, None, (.92, .55), (0, -.7)); bloc(C, (.2, 81.95, 10.3), (6.8, 1.55, 3.4), ROSE, None, (.97, .88), (0, -.15)); bloc(C, (.2, 80.75, 9.0), (6.2, 1.1, 2.0), NOIRE)
    bloc(C, (1.0, 78.15, 10.2), (4.2, 4.1, 3.8), ROSE, None, (.98, .94)); bloc(C, (-1.65, 76.8, 10.9), (1.6, 5.0, 2.8), ROSE, None, (.95, .92)); bloc(C, (4.25, 77.6, 10.6), (1.5, 6.6, 2.6), ROSE, (0, 0, 3), (.95, .9)); bloc(C, (1.0, 75.3, 9.8), (4.4, 1.9, 3.4), ROC2)   # la grande plaque du menton, ses deux crocs
    bloc(C, (0, 82, -7.8), (11.4, 12, 3.4), ROC2, None, (.86, .9), (0, .4)); bloc(C, (0, 86.0, -8.6), (6.6, 8.6, 2.6), ROC, None, (.9, .9))
    # la couronne d'aiguilles
    cristal(C, (0, 92.2, 1.2), (0, 1, .05), 3.6, 9.4, 0, .20, 3.9)
    for x, y, z, N, l, h in ((-3.7, 91.4, 4.6, (-.05, 1, .05), 2.2, 4.8), (-4.9, 91.2, 1.2, (-.10, 1, 0), 2.3, 7.0), (-7.0, 90.2, 3.6, (-.16, 1, .04), 1.9, 4.2), (-7.6, 90.0, .2, (-.26, 1, -.04), 2.5, 5.4), (4.0, 91.4, 4.4, (.05, 1, .05), 2.3, 4.6), (5.0, 91.2, .8, (.10, 1, 0), 2.2, 6.8), (7.4, 90.2, 1.8, (.22, 1, 0), 2.3, 5.0),
                                 (-9.0, 85.6, -2.4, (-.42, 1, -.10), 2.3, 4.8), (-8.0, 87.4, -5.0, (-.34, 1, -.30), 2.9, 5.2), (0.6, 91.2, -5.2, (.02, 1, -.22), 2.6, 5.6), (-4.0, 90.6, -6.0, (-.16, 1, -.30), 2.2, 4.4), (4.6, 90.6, -5.2, (.16, 1, -.26), 2.3, 4.2), (8.6, 86.4, -4.0, (.38, 1, -.20), 2.1, 4.0)): cristal(C, (x, y, z), N, l, h, 8*(x % 3-1), .18)
def torse(C):
    C.os("torse"); octo(C, (0, 61.5, -.5), (33, 23.5, 21), None, NOIRE, 7, 6, bas=(.76, .86)); octo(C, (0, 70.6, -.6), (30, 7.6, 20), None, NOIRE, 7, 6, haut=(.74, .8)); octo(C, (0, 50.2, 0), (24.5, 4.4, 17.6), None, NOIRE, 5, 5)
    bloc(C, (0, 77.2, .2), (10.4, 7.4, 10.6), NOIRE)   # le cou
    for s in (-1, 1):
        # les pectoraux : trois rangs de dalles qui tournent autour de la poitrine
        bloc(C, (s*11.6, 66.9, 8.4), (10.4, 8.6, 8.2), ROC, (-6, s*24, s*5), (.84, .82), (-s*.6, -.5)); bloc(C, (s*12.2, 58.2, 8.0), (9.6, 6.6, 7.0), ROC2, (4, s*26, -s*7), (.96, .94)); bloc(C, (s*7.3, 52.3, 8.6), (4.4, 5.2, 4.4), ROC2, (0, s*10, 0)); bloc(C, (s*11.3, 52.2, 6.2), (4.6, 5.4, 5.6), ROC2, (0, s*30, 0))
        bloc(C, (s*15.8, 62.0, .4), (5.0, 13.0, 15.0), ROC2, (0, 0, -s*7), (.92, .9)); bloc(C, (s*13.2, 53.2, -.6), (4.4, 6.4, 13.0), ROC2, (0, 0, -s*9))
        bloc(C, (s*9.8, 76.0, 3.9), (5.4, 4.6, 14.6), ROC, rot(0, -s*18, 0)@rot(20, 0, -s*30), (.86, .96)); bloc(C, (s*9.6, 75.4, -6.6), (6.4, 4.6, 7.0), ROC2, (-16, s*8, -s*26), (.88, .9))   # les deux sangles de pierre, de l'epaule au sternum
    bloc(C, (0, 71.3, 9.9), (9.8, 4.0, 4.6), ROC, (-5, 0, 0), (.96, .9))
    # le cadre du coeur
    z = 12.6; bloc(C, (0, 67.25, z), (12.2, 3.3, 5.0), CADRE, None, (.96, .9), (0, -.2)); bloc(C, (0, 52.3, z), (14.2, 4.2, 5.0), CADRE, None, (.99, .94)); [bloc(C, (s*5.75, 60, z-.2), (3.0, 11.4, 4.8), ROC3) for s in (-1, 1)]; [bloc(C, (s*6.0, 64.9, z+.1), (1.7, 2.0, 5.0), CADRE) for s in (-1, 1)]; [bloc(C, (s*6.2, 55.1, z+.1), (1.8, 2.2, 5.0), CADRE) for s in (-1, 1)]
    bloc(C, (0, 51.0, z+.9), (4.6, 6.6, 4.6), ROC3, None, (.98, .96)); bloc(C, (0, 48.6, z-1.2), (11.4, 3.0, 4.0), ROC2); [orfevre(C, (s*8.9, 60.1, z-.1), (3.3, 6.9, 5.4), None, (.90, .84)) for s in (-1, 1)]
    zc = z-.4; C.plan((-4.4, 54.2, zc-.12), (4.4, 54.2, zc-.12), (4.4, 65.8, zc-.12), (-4.4, 65.8, zc-.12), NOIRE, 2.4); C.os("coeur"); n0 = len(C.R); C.plan((-4.3, 54.3, zc), (4.3, 54.3, zc), (4.3, 65.7, zc), (-4.3, 65.7, zc), feu_, 2.4)
    for s in (-1, 1): C.plan(*[(s*4.24, y, zz) for y, zz in (((54.3, z+2.2), (54.3, zc), (65.7, zc), (65.7, z+2.2)) if s > 0 else ((54.3, zc), (54.3, z+2.2), (65.7, z+2.2), (65.7, zc)))][::-1 if 0 else 1], lambda S: reflet_(S)*.9)
    C.plan((-4.3, 65.6, z+2.2), (4.3, 65.6, z+2.2), (4.3, 65.6, zc), (-4.3, 65.6, zc), lambda S: reflet_(S)*.7); C.plan((-4.3, 54.4, zc), (4.3, 54.4, zc), (4.3, 54.4, z+2.2), (-4.3, 54.4, z+2.2), lambda S: reflet_(S)*1.05); brille(C, n0); C.os("torse")
    # le dos : de grandes dalles qui se chevauchent
    bloc(C, (0, 75.4, -8.0), (13.0, 6.6, 6.4), ROC2, (-10, 0, 0), (.84, .9)); bloc(C, (3.0, 67.9, -11.8), (13.6, 13.4, 4.4), ROC3, (-3, 0, 0), (.97, .92), (0, .4)); bloc(C, (-5.2, 64.6, -12.8), (11.6, 12.6, 4.4), ROC3, (-2, 0, 0), (.97, .92), (0, .3)); bloc(C, (.3, 55.4, -11.0), (11.8, 9.8, 4.0), ROC, None, (.98, .94)); bloc(C, (-2.4, 53.0, -12.0), (6.8, 10.2, 3.8), ROC3, None, (.97, .94)); bloc(C, (-8.4, 73.0, -10.6), (7.0, 3.2, 4.4), ROC, (-6, 0, 0))
    for s in (-1, 1): bloc(C, (s*12.6, 65.4, -8.6), (8.6, 14.0, 6.4), ROC2, (0, -s*22, -s*4), (.9, .9)); bloc(C, (s*10.6, 53.6, -8.4), (7.4, 7.4, 5.2), ROC2, (0, -s*20, 0))
def bassin(C):
    C.os("bassin"); octo(C, (0, 44.4, 0), (25, 8.6, 18), None, NOIRE, 5, 5); bloc(C, (0, 38.6, 0), (9.6, 7.6, 11.4), NOIRE, None, (1.3, 1.1))
    for s in (-1, 1): bloc(C, (s*9.6, 45.6, 7.8), (11.2, 6.6, 6.0), ROC2, (-4, s*12, -s*13), (.96, .88)); bloc(C, (s*9.4, 45.6, -7.8), (11.0, 6.6, 6.0), ROC2, (4, -s*12, -s*12), (.96, .88)); bloc(C, (s*14.4, 44.6, 0), (4.6, 7.0, 15.6), ROC2, (0, 0, -s*12), (.86, .92))
    bloc(C, (0, 40.6, -10.4), (8.6, 9.6, 3.2), ROC, (4, 0, 0), (.99, .94)); C.os("pagne"); bloc(C, (0, 42.9, 10.0), (8.6, 8.8, 3.6), ROC, None, (.99, .94)); bloc(C, (-.6, 36.6, 9.9), (5.0, 5.6, 3.4), ROC, None, (1, .96)); bloc(C, (2.6, 39.6, 9.4), (3.0, 2.6, 2.6), ROC2)
def bras(C, s):
    l = "g" if s > 0 else "d"; R = rot(0, 0, s*A24); q = lambda d, x=0., z=0.: le_bras(s, d, x, z); C.os("bras_"+l)
    # l'epaule : une dalle inclinee qui couvre tout, puis un anneau
    octo(C, q(2.2, 1.0), (11, 12, 16), R, NOIRE, 3, 4); bloc(C, q(-3.2, -1.0), (15.0, 6.6, 21.0), ROC, R@rot(0, 0, -s*4), (.80, .84)); bloc(C, q(1.6, 7.0), (4.6, 12.0, 20.4), ROC, R@rot(0, 0, -s*3), (.86, .94), (-s*.6, 0)); bloc(C, q(2.6, 1.0, 9.2), (12.4, 9.4, 4.2), ROC2, R, (.94, .8)); bloc(C, q(2.6, 1.0, -9.2), (12.4, 9.4, 4.2), ROC2, R, (.94, .8))
    bise(C, q(10.2, 1.2), (18.4, 8.0, 21.4), R@rot(0, 0, s*3), ROC, 4.4, 5.0, 1.3); octo(C, q(16.6, .6), (12.6, 9.0, 14.0), R, NOIRE, 3.4, 3.6)
    if s < 0:   # la grande grappe de son epaule droite
        for d, x, z, N, a, h in ((-2.0, 5.0, 0., (-.30, 1, .03), 7.0, 14.0), (-1.4, 2.2, 8.2, (-.12, 1, .42), 6.0, 9.0), (2.0, 7.6, 9.0, (-.40, 1, .56), 5.8, 6.6), (5.6, 4.4, 10.4, (-.30, 1, .80), 4.6, 4.6), (1.4, 9.4, .8, (-.78, 1, .04), 5.2, 7.6), (4.4, 9.8, 4.6, (-.95, 1, .22), 3.8, 5.6), (-.6, 5.2, -7.4, (-.30, 1, -.34), 4.8, 7.6), (-3.4, -3.4, -3.0, (.02, 1, -.06), 4.2, 7.6), (-3.0, -5.6, -7.0, (.10, 1, -.24), 3.6, 5.8), (4.0, 9.6, -5.4, (-.95, 1, -.32), 3.6, 5.4), (-3.6, -7.6, 1.6, (.12, 1, .06), 3.4, 6.2)): cristal(C, q(d, x, z), N, a, h, 14*(x % 2-.8), .15)
    C.os("avant_"+l); octo(C, q(20.5), (12.0, 9.0, 13.4), R, NOIRE, 3.4, 3.6); bise(C, q(24.8, .4), (17.0, 7.4, 18.8), R@rot(0, 0, s*4), ROC, 4.4, 4.8, 1.2); octo(C, q(29), (13, 9, 15), R, NOIRE, 3.6, 4); bise(C, q(31.4, 1.0), (20.6, 7.8, 21.6), R@rot(0, 0, s*5), ROC, 5.2, 5.6, 1.3)
    G = ((27.6, 8.8, 1.0, 1.0, 3.9, 8.6), (29.8, 9.6, 5.0, .9, 3.8, 5.6), (30.6, 10.6, -3.0, 1.05, 3.5, 5.4), (32.6, 10.8, 2.0, 1.3, 3.0, 3.8)) if s < 0 else ((29.4, 9.4, -2.4, .9, 3.5, 6.2), (31.0, 10.4, 1.6, 1.1, 3.2, 4.6))
    for d, x, z, p, a, h in G: cristal(C, q(d, x, z), (s*p, 1, .12*np.sign(z)), a, h, 10*z, .15)
    # la main : la paume, trois doigts, le pouce
    C.os("main_"+l); octo(C, q(37.5, 1.5), (11.0, 8, 14), R, NOIRE, 3, 3.6); octo(C, q(42.6, 3.6), (9.8, 12, 18.6), R, ROC2, 2.6, 4.4, haut=(.94, .9)); bloc(C, q(41.4, 8.6), (3.0, 9.4, 14.4), ROC, R, (.86, .9)); [bloc(C, q(46.4, 8.2, z), (4.2, 5.2, 5.5), ROC, R@rot(0, 0, s*6), (.94, .94)) for z in (-6.1, 0, 6.1)]
    C.os("doigts_"+l); [(bloc(C, q(51.4, 4.2, z), (6.2, 8.6, 5.7), ROC, R, (1.02, 1.0)), bloc(C, q(51.2, 7.3, z), (1.4, 6.4, 4.7), ROC3, R, (.9, .9))) for z in (-6.1, 0, 6.1)]
    C.os("bouts_"+l); [(bloc(C, q(58.6, 4.1, z), (5.8, 7.6, 5.4), ROC, R, (1.05, 1.04)), bloc(C, q(58.4, 7.0, z), (1.4, 5.6, 4.4), ROC3, R, (.9, .9))) for z in (-6.1, 0, 6.1)]
    C.os("pouce_"+l); bloc(C, q(41.6, -4.0, 10.0), (6.0, 8.2, 5.4), ROC, R@rot(-22, 0, 0), (.96, .96)); bloc(C, q(48.0, -4.4, 12.0), (5.4, 6.4, 5.0), ROC, R@rot(-8, 0, 0), (1.05, 1.05))
def jambe(C, s):
    l = "g" if s > 0 else "d"; C.os("cuisse_"+l); R = rot(0, 0, s*13); q = lambda d, x=0., z=0.: V3(s*10.5, 43, 0)+R@V3(s*x, -d, z)
    octo(C, q(9), (14.0, 22, 15.6), R, NOIRE, 3.6, 4); bloc(C, q(6.0, 0, 7.0), (11.4, 10.4, 5.0), ROC2, R@rot(-3, 0, 0), (.95, .9)); bloc(C, q(13.0, .2, 7.2), (12.8, 7.0, 5.6), ROC, R@rot(2, 0, 0), (.95, .9)); bloc(C, q(7.0, 0, -7.0), (11.6, 13.0, 4.8), ROC2, R, (.95, .9)); bloc(C, q(13.6, 0, -7.2), (12.6, 6.0, 5.2), ROC, R, (.95, .9)); bloc(C, q(6.6, 6.6, 0), (4.0, 11.4, 13.4), ROC2, R, (.84, .92)); bloc(C, q(13.4, 6.6, 0), (4.4, 7.0, 15.0), ROC2, R, (.94, .94)); bloc(C, q(13.0, -6.0, 0), (3.4, 7.0, 14.0), ROC2, R)
    # la grappe de la cuisse : des batonnets couches contre la pierre
    for d, x, z, N, a, h in ((9.6, 8.0, 7.4, (s*.40, 1, .16), 3.9, 8.4), (6.2, 5.2, 9.0, (s*.34, 1, .10), 3.3, 5.6), (11.6, 9.6, 3.6, (s*.42, 1, 0), 3.2, 5.0), (13.2, 7.2, 8.6, (s*.3, 1, .2), 3.0, 4.2)): cristal(C, q(d, x, z), N, a, h, 6, .10)
    C.os("tibia_"+l); R = rot(0, 0, s*7); q = lambda d, x=0., z=0.: V3(s*15.5, 24.5, 0)+R@V3(s*x, -d, z)
    octo(C, q(-.6), (12.6, 7.6, 14), R, NOIRE, 3.4, 3.6); bise(C, q(4.6, .3, .4), (19.0, 9.8, 20.0), R@rot(0, 0, s*3), ROC, 4.6, 5.0, 1.3); octo(C, q(11.6), (13.6, 9.4, 15.2), R, NOIRE, 3.4, 3.8); bloc(C, q(11.2, 0, 7.2), (10.6, 6.0, 3.6), ROC2, R, (.94, .9)); bloc(C, q(11.6, 6.4, -.6), (3.4, 6.4, 11.4), ROC2, R, (.9, .9)); bloc(C, q(11.2, 0, -7.4), (10.6, 6.6, 3.2), ROC2, R, (.94, .9))
    for d, x, z, N, a, h in (((5.6, 10.0, 4.6, (s*.18, 1, .10), 3.8, 6.8), (4.4, 10.4, .4, (s*.26, 1, 0), 3.0, 5.0), (8.0, 9.8, 1.8, (s*.14, 1, 0), 2.9, 3.6)) if s < 0 else ((5.8, 9.8, -3.6, (s*.18, 1, -.10), 3.5, 6.2), (7.4, 10.0, .6, (s*.16, 1, 0), 2.9, 3.8))): cristal(C, q(d, x, z), N, a, h, 6, .10)
    C.os("pied_"+l); R = rot(0, s*6, 0); q = lambda x, y, z: V3(s*17.6, 0, 0)+R@V3(s*x, y, z); octo(C, q(0, 9.6, -1.4), (16.6, 5.0, 17.0), R, ROC2, 4, 4.4, haut=(.86, .84)); bise(C, q(.2, 4.0, 3.2), (22.6, 8.0, 29.0), R, ROC, 5.0, 6.4, 1.3)
    bloc(C, q(.2, 9.7, 9.4), (13.0, 4.6, 9.4), ROC3, R@rot(7, 0, 0), (.80, .62), (0, -1.6)); bloc(C, q(.2, 4.2, 17.6), (12.4, 7.0, 3.2), ROC3, R, (.94, .8), (0, -.3)); bloc(C, q(8.6, 3.0, 15.4), (5.2, 5.6, 5.4), ROC2, R@rot(0, 24, 0) if s < 0 else R@rot(0, 24, 0), (.9, .9)); bloc(C, q(-8.4, 3.0, 15.2), (5.0, 5.6, 5.2), ROC2, R@rot(0, -24*s, 0), (.9, .9)); bloc(C, q(0, 4.0, -11.4), (13.0, 7.2, 3.6), ROC2, R, (.94, .8), (0, .3))
def pioche(C, o=(0, 0, 0)):
    """La pioche, debout ; o : le milieu de la prise (a cinquante du pommeau)."""
    q = lambda x, y, z=0.: V3(*o)+V3(x, y-50, z); octo(C, q(0, 46), (5.7, 74, 5.7), None, ROC2, 1.7, 1.7, sans="hb"); bise(C, q(0, 5), (10.8, 10, 10.8), None, ROC, 2.6, 2.6, 1.1)
    for y in (22.0, 40.0, 62.0, 74.6): n0 = len(C.R); octo(C, q(0, y), (8.6, 4.6, 8.6), None, or_(), 2.1, 2.1, haut=(.98, .98)); brille(C, n0)
    m = ROC; bloc(C, q(0, 84.2), (11.0, 12.6, 9.6), ROC, None, (.97, .94)); bloc(C, q(-8.0, 84.6), (6.4, 9.6, 7.8), ROC2, (0, 0, 5), (.96, .92)); bloc(C, q(8.0, 84.4), (6.4, 10.4, 7.8), ROC2, (0, 0, -6), (.94, .92)); bloc(C, q(12.8, 85.0), (5.2, 6.4, 6.8), ROC2, (0, 0, -24), (.96, .9))
    for c, d, R in (((.2, 91.6, 0), (8.0, 3.4, 8.4), None), ((1.4, 92.8, .4), (6.4, 3.4, 6.4), None), ((-12.6, 83.8, 0), (5.4, 6.6, 6.6), (0, 0, 14)), ((-16.2, 81.0, 0), (4.8, 6.4, 5.8), (0, 0, 24))): orfevre(C, q(*c), d, R, (.94, .92))
    n0 = len(C.R); L = [(6.2, 81.6, 4.4), (11.8, 80.0, 4.3), (16.4, 76.0, 4.0), (19.4, 70.6, 3.2), (20.4, 65.4, 1.5), (20.8, 60.8, .25)]   # la grande lame : elle plonge, et finit en pointe
    for i in range(len(L)-1):
        (x0, y0, r0), (x1, y1, r1) = L[i], L[i+1]; t = un(V3(x1-x0, y1-y0, 0)); n = V3(-t[1], t[0], 0); e0, e1 = 6.2*(r0/4.4)**.6, 6.2*(max(r1, .6)/4.4)**.6; k = .5 if i < 3 else 0; a, b = V3(x0, y0, 0)-t*k, V3(x1, y1, 0)+t*k
        hexa(C, lambda x, y, z: q(0, 0)+(b+n*(y*r1*1.03) if x > 0 else a+n*(y*(r0+.45*(i % 2)))) + V3(0, 0, z*(e1 if x > 0 else e0)/2), or_())
    brille(C, n0)
def colosse(avec=True, res=3.0):
    C = Geant("minier", OSC); C.res = res; tete(C); torse(C); bassin(C); [(bras(C, s), jambe(C, s)) for s in (-1, 1)]
    if avec: C.os("pioche"); pioche(C, OSC["pioche"][1])
    return C
if __name__ == "__main__" and "--vue" in sys.argv:
    C = colosse(False); PC = Geant("pioche_minier", SEUL); PC.os("corps"); pioche(PC); [x.ombre_(.60) for x in (C, PC)]; [x.range_(1024 if x is C else 512) for x in (C, PC)]; print("facettes", len(C.Q), len(PC.Q), "atlas", C.atlas.shape, PC.atlas.shape)
    S = Image.new("RGB", (2400, 760)); [S.paste(image([(C, (0, 0, 0)), (PC, (52, 50, 4))], 600, 760, a, 4., (x, 49, 0), ht=122), (600*i, 0)) for i, (a, x) in enumerate(((0, 8), (-25, 6), (-90, 0), (180, 8)))]; S.save("/tmp/a/col.png"); image([(C, (0, 0, 0))], 900, 900, -18, 4, (0, 84, 0), ht=40).save("/tmp/a/col2.png")
# ------------------------------------------------------------------ ce qu'il arrache a la mine : un rocher et ses pepites, une gerbe d'aiguilles d'or
def rocher(graine=4):
    C = Geant("roc_mine", SEUL); C.res = 1.7; C.os("corps"); r = np.random.default_rng(graine); octo(C, (0, 0, 0), (19, 17, 18), (8, 12, 6), ROC2, 5, 5, haut=(.74, .72), bas=(.70, .74))
    for i in range(9): N = un(r.normal(size=3)); m = (ROC, ROC2, ROC3)[i % 3]; bloc(C, N*7.2, (r.uniform(8, 12), r.uniform(6, 9), r.uniform(8, 12)), m, tuple(r.uniform(-40, 40, 3)), (.84, .86))
    for i in range(7): N = un(r.normal(size=3)+(0, .35, 0)); cristal(C, N*9.4, N, r.uniform(2.8, 4.4), r.uniform(4, 7), r.uniform(0, 90), .2)
    return C
def gerbe():
    C = Geant("filon_mine", SEUL); C.res = 1.7; C.os("corps"); r = np.random.default_rng(9)
    for i in range(10): a = i*.63+r.uniform(-.2, .2); d = r.uniform(8, 13.5); bloc(C, (np.cos(a)*d, 1.0, np.sin(a)*d), (r.uniform(5, 8), r.uniform(4, 7), r.uniform(4, 7)), (ROC, ROC2, ROC3)[i % 3], (r.uniform(-16, 16), r.uniform(0, 90), r.uniform(-16, 16)), (.8, .84))
    for x, z, a, h, px, pz in ((0, 0, 8.4, 40, .02, .03), (-6.2, 2.2, 6.4, 27, -.26, .08), (5.6, 3.6, 6.2, 30, .22, .14), (2.4, -6.2, 5.8, 25, .10, -.26), (-4.6, -5.2, 5.2, 19, -.26, -.26), (9.6, -2.0, 4.6, 16, .46, -.06), (-9.8, -1.4, 4.4, 14, -.50, 0), (1.0, 8.6, 4.8, 15, .02, .48)): cristal(C, (x, -2, z), (px, 1, pz), a, h, 20*(x % 3), .22)
    return C
def icone():
    """L'image de la pioche dans l'inventaire : la sculpture, de trois quarts, posee en biais, en trente-deux points."""
    P = Geant("pioche_minier", SEUL); P.os("corps"); pioche(P); P.ombre_(.45); P.range_(512); P.M = {"corps": (rot(0, 0, -45)@rot(0, -24, 0), V3(-2, -1, 0))}; W = 768; A, B = [np.asarray(image([(P, (0, y, 0))], W, W, 0, 0, (0, y, 0) if y == 0 else (0, 0, 0), ht=88).convert("RGB")).astype(float) for y in (0, 5000)]
    a = (np.abs(A-B).sum(-1) > 14).astype(float); n = 32; k = W//n; r = lambda X: X.reshape(n, k, n, k, -1).mean((1, 3)); al = r(a[..., None])[..., 0]; c = r(A*a[..., None])/np.maximum(al, 1e-6)[..., None]; plein = al > .42; c = np.clip((c-96)*1.18+112, 0, 255); o = np.zeros((n, n, 4), np.uint8); o[plein, :3] = c[plein]; o[plein, 3] = 255; v = np.pad(plein, 1); bord = (v[:-2, 1:-1] | v[2:, 1:-1] | v[1:-1, :-2] | v[1:-1, 2:]) & ~plein; o[bord] = (38, 26, 30, 255); Image.fromarray(o).save("src/main/resources/assets/onepiecemod/textures/item/pioche_colosse.png", optimize=True)
if __name__ == "__main__" and "--icone" in sys.argv: icone()
