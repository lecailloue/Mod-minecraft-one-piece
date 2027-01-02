"""Le vieil arbre : le boss de l'arbre colossal de l'ile d'automne. Un gardien de bois, des bois de cerf d'ou pendent deux lanternes, un manteau de feuilles rouges et or, une rune sur la poitrine, et un baton en crosse plus haut que lui. Et ses trois sortes d'enfants.
Mesures prises sur les planches du joueur. L'unite : il en fait quatre-vingt-seize, du sol au sommet du crane ; il regarde z+, sa droite vers x-. Usage : python3 tools/vege/ancetre.py --vue ; les gestes : ancetre_gestes.py ; le dessin : client/AncetreRenderer."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from geolier import *
from minier import octo
ABR = 13.
def le_bras(s, d, x=0., z=0.): return V3(s*18.5, 75, -.5)+rot(0, 0, s*ABR)@V3(s*x, -d, z)   # un point du bras : d, la distance a l'epaule ; x, vers le dehors
P_ = lambda s, d, x=0., z=0.: tuple(float(v) for v in le_bras(s, d, x, z))
OSC = {"bassin": (None, (0, 54, 0)), "torse": ("bassin", (0, 57, 0)), "tete": ("torse", (0, 82, 1)), "yeux": ("tete", (0, 90, 6)), "barbe": ("tete", (0, 87.5, 7)), "rune": ("torse", (0, 64, 10)), "cape_a": ("torse", (0, 84, -8)), "cape_b": ("cape_a", (0, 62, -13)),
       "bois_d": ("tete", (-4, 96, 0)), "bois_g": ("tete", (4, 96, 0)), "lanterne_d": ("bois_d", (-28.6, 104.5, 0)), "lanterne_g": ("bois_g", (30, 103, 0)),
       **{k+"_"+l: v for l, s in (("d", -1), ("g", 1)) for k, v in {"bras": ("torse", P_(s, 0)), "avant": ("bras_"+l, P_(s, 25)), "main": ("avant_"+l, P_(s, 44)), "doigts": ("main_"+l, P_(s, 54.2, 3.4)), "bouts": ("doigts_"+l, P_(s, 60.4, 3.4)), "pouce": ("main_"+l, P_(s, 46.5, -3.0, 6.4)),
          "cuisse": ("bassin", (s*8, 53, 0)), "tibia": ("cuisse_"+l, (s*12.4, 33, 1.5)), "pied": ("tibia_"+l, (s*17, 10, 0))}.items()}, "pioche": ("main_d", P_(-1, 51.6, -4.2, 0)), "lanterne_b": ("pioche", tuple(V3(*P_(-1, 51.6, -4.2, 0))+(-1, 43, 0)))}
# ------------------------------------------------------------------ les matieres
def ecorce(c, arete=.55, fil=1.):
    """Du bois taille : le fil qui descend, des plaques de teinte, quelques fentes, les aretes eclaircies par l'usure. Pas de quadrillage."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine+5); X = S.X; g = brume(X*V3(1, .16, 1), 1.5, 1); k = 1+fil*(.13*g+.07*brume(X*V3(1.9, .30, 1.9), 1., 2))+.09*brume(X, 8.)+.05*brume(X, 2.2, 3)+.04*(r.random(S.a.shape)-.5)+.14*(S.b/max(S.h, 1e-6)-.5)
        k = k-.16*fil*np.clip(1-np.abs(g+.30)/.09, 0, 1)
        for _ in range(int(3+S.w*S.h/16)): x, y, l, h = r.uniform(-S.w/2, S.w/2), r.uniform(0, S.h), r.uniform(.4, 1.6), r.uniform(.8, 3.4); k = k+np.where((np.abs(S.a-x) < l) & (np.abs(S.b-y) < h), r.uniform(-.09, .08), 0)
        o = base(S, c)*np.clip(k, .45, 1.5)[..., None]; e = np.clip((1.05-S.bd)/.65, 0, 1)*(.55+.55*np.clip(brume(X, 1.9, 6)+.45, 0, 1))*arete; return melange(o, c*.55+V3(112, 76, 52), np.clip(e, 0, .9))
    return f
BO, BO2, BO3, BO4 = ecorce((134, 80, 55)), ecorce((104, 61, 43)), ecorce((160, 101, 70), .7), ecorce((66, 40, 32), .3); OR_, OR2 = dore(V3(244, 166, 46)), dore(V3(204, 126, 34))
def feuil(c):
    c = np.asarray(c, float)
    def f(S): r = np.random.default_rng(S.graine); k = np.clip(1+.09*brume(S.X, 2.0, 1)+.05*(r.random(S.a.shape)-.5)+.20*(S.b/max(S.h, 1e-6)-.6), .5, 1.06)[..., None]; e = np.clip(1.1-S.bd, 0, 1)[..., None]; return melange(base(S, c)*k, np.minimum(c*1.12+18, 255), .5*e[..., 0] if np.ndim(e) > 2 else .5*e)
    return f
RO = [feuil(c) for c in ((214, 30, 52), (190, 22, 44), (232, 50, 66), (168, 18, 40))]; JA = [feuil(c) for c in ((240, 152, 34), (232, 132, 28), (246, 168, 48))]; OG = [feuil((238, 114, 34)), feuil((226, 96, 30))]
def flamme_(S): d = np.maximum(np.abs(S.a)/max(S.w/2, .1), np.abs(S.b/max(S.h, 1e-6)-.5)*2); k = np.clip(1.06-d, 0, 1)[..., None]; return V3(240, 138, 14)*(1-k)+V3(255, 244, 150)*k
def feuille(C, c, N, l, m, tour=0., ep=.34):
    """Une feuille : une croix epaisse, tournee vers N."""
    N = un(V3(*N)); u = V3(0, 1, 0)-N*N[1]; u = un(u) if np.linalg.norm(u) > .25 else un(V3(0, 0, -1)+N*N[2]+V3(0, .01, 0)); R = np.stack([np.cross(u, N), u, N], 1)@rot(0, 0, tour); c = V3(*c); bloc(C, c, (l, l*.38, l*ep), m, R, (1, 1)); bloc(C, c, (l*.38, l, l*ep*1.10), m, R, (1, 1))
def touffe(C, c, r3, n, mats, graine, l=5.2, haut=.35, sens=None):
    """Une touffe : des feuilles tournees vers le dehors, serrees."""
    r = np.random.default_rng(graine); c, r3 = V3(*c), V3(*(r3 if np.ndim(r3) else (r3,)*3))
    for i in range(n):
        t = i*2.39996+r.uniform(-.3, .3); z = 1-2*(i+.5)/n; z = max(z, -.72); q = np.sqrt(max(0, 1-z*z)); N = V3(q*np.cos(t), z, q*np.sin(t)); N2 = un(N+V3(0, haut, 0)); feuille(C, c+N*r3, N2, l*r.uniform(.9, 1.2), mats[int(r.integers(len(mats)))], r.uniform(-9, 9))
def poutre(C, a, b, w0, w1, m, tour=0., d=1., debord=.35):
    """Une poutre de bois, de a vers b."""
    a, b = V3(*a), V3(*b); R = vers(b-a, tour); L = np.linalg.norm(b-a); hexa(C, lambda x, y, z: a+R@V3(x*(w1 if y > 0 else w0)/2, (L+w1*debord if y > 0 else -w0*debord), z*(w1 if y > 0 else w0)*d/2), m)
def branche(C, P, w0, w1, mats=(0,), d=1.):
    for i in range(len(P)-1): f0, f1 = i/(len(P)-1), (i+1)/(len(P)-1); poutre(C, P[i], P[i+1], w0+(w1-w0)*f0, w0+(w1-w0)*f1, (BO, BO3, BO2)[i % 2 if len(mats) else 0], 0, d)
def lanterne(C, c, l=4.3, h=5.4):
    c = V3(*c); n0 = len(C.R); bloc(C, c, (l*.86, h*.74, l*.86), flamme_); brille(C, n0); [bloc(C, c+V3(0, s*h*.43, 0), (l*1.06, h*.15, l*1.06), OR2) for s in (-1, 1)]; [bloc(C, c+V3(x*l*.47, 0, z*l*.47), (l*.16, h*.86, l*.16), OR2) for x in (-1, 1) for z in (-1, 1)]; bloc(C, c+V3(0, h*.56, 0), (l*.5, h*.14, l*.5), OR_)
def chaine(C, x, y0, y1, z=0., e=.55):
    fc = fer(V3(150, 104, 58), .3, False, .2); [(bloc(C, (x, y+1, z), (1.9, 2.3, e), fc) if i % 2 else bloc(C, (x, y+1, z), (e, 2.3, 1.9), fc)) for i, y in enumerate(np.arange(y0, y1-.5, 1.9))]
# ------------------------------------------------------------------ la tete et ses bois
def tete(C):
    C.os("tete"); octo(C, (0, 89, 0), (13.0, 15, 12.4), None, BO2, 2.6, 2.6, haut=(1.04, 1.04)); octo(C, (0, 84, -2), (14.6, 9, 11), None, BO2, 3, 3); z = 6.2
    for x, y0, y1, d in ((-5.6, 82, 97.6, .5), (-3.0, 84, 98.6, .9), (3.0, 84, 98.2, .9), (5.6, 82, 97.0, .5)): bloc(C, (x, (y0+y1)/2, -5.8-d), (2.7, y1-y0, 2.2), BO if x > 0 else BO3)
    bloc(C, (0, 94.0, z+.9), (2.7, 9.2, 3.0), BO3, None, (.9, .8), (0, -.3)); bloc(C, (0, 88.6, z+1.5), (2.9, 2.6, 3.2), BO3, None, (.9, .7))   # l'arete du front, le nez
    for s in (-1, 1):
        bloc(C, (s*4.4, 93.0, z+.9), (6.6, 2.7, 3.4), BO3, (0, s*6, s*13), (.96, .84)); bloc(C, (s*4.7, 95.5, z-.2), (5.6, 2.8, 2.8), BO, (0, s*8, s*10), (.9, .8)); bloc(C, (s*6.2, 89.6, z-1.4), (2.2, 6.6, 3.6), BO, (0, s*16, s*4)); bloc(C, (s*4.1, 87.4, z+.2), (4.8, 2.4, 2.4), BO, (0, s*8, -s*16), (.9, .8)); bloc(C, (s*3.3, 90.4, z-.5), (4.6, 2.7, 1.0), uni((38, 22, 18)))
        C.os("yeux"); n0 = len(C.R); bloc(C, (s*3.1, 90.45, z+.12), (3.3, 1.6, 1.0), lambda S: base(S, (255, 168, 16))+np.array((0, 74, 120))*np.clip(1-np.hypot(S.a/1.3, (S.b-S.h/2)/.7), 0, 1)[..., None], (0, 0, s*8), sans="r"); brille(C, n0); C.os("tete")
        for y, l, a in ((91.5, 6.4, 24), (86.6, 5.0, -14)): bloc(C, V3(s*6.4, y, -1.6)+rot(0, 0, s*a)@V3(s*l/2, 0, 0), (l, 2.3, 2.6), BO, (0, s*16, s*a), (.9, .9))   # des rameaux sur les tempes
    C.os("barbe"); M = (BO, BO3, BO2)
    for i, (x, a, h, w, dz) in enumerate(((0, 0, 14.6, 3.3, 1.5), (-2.5, 9, 11.4, 2.6, .9), (2.5, -9, 12.2, 2.6, .9), (-4.1, 20, 10.0, 2.4, .5), (4.1, -20, 9.4, 2.4, .5), (-5.4, 33, 8.6, 2.2, -.2), (5.4, -33, 9.0, 2.2, -.2), (-1.3, 4, 8.8, 2.0, 2.3), (1.3, -5, 8.0, 2.0, 2.3))): bloc(C, V3(x*.62, 88.2, z+dz)+rot(-3, 0, -a)@V3(0, -h/2, 0), (w, h, 2.1), M[i % 3], (-3, 0, -a), (.84, .96))
def bois(C):
    """Les deux ramures : des poutres brisees, des rameaux, les touffes, et de quoi pendre une lanterne a chacune."""
    C.os("bois_d"); D = [(-3.4, 95, 0), (-11.5, 97.6, -1), (-15.6, 104, -1.5), (-26, 105.2, -1), (-29, 110, -1.5), (-33.5, 111, -2)]; branche(C, D, 5.6, 3.8); branche(C, [(-16.4, 104, -1.5), (-17.2, 111, -2)], 3.4, 2.8); branche(C, [(-24, 104.8, -1), (-21.6, 99.6, .6), (-25.4, 97.6, 1.2)], 3.0, 2.0)
    C.os("bois_g"); G = [(3.4, 95, 0), (8.4, 99, -.6), (16.4, 98.4, -1), (21, 94.6, -1), (26, 101, -1.4), (30.6, 101.6, -1)]; branche(C, G, 5.6, 4.0); branche(C, [(15, 98.4, -1), (17.6, 103.2, -1.4)], 3.2, 2.6); branche(C, [(25.6, 101, -1.4), (26.8, 108, -1.8)], 3.6, 2.8)
    C.os("bois_d"); touffe(C, (-38.5, 108.4, -2), (8.6, 5.4, 6), 17, RO[:3], 1); touffe(C, (-30, 104.6, 0), (4.4, 4.4, 4.6), 8, RO[:3], 2); touffe(C, (-35, 115, -2), (4.6, 2.6, 4), 7, JA, 3); touffe(C, (-25.6, 113.6, -2), (4.6, 3.0, 4), 8, JA, 4); touffe(C, (-12.6, 110.4, -2), (4.0, 2.8, 3.6), 7, JA, 5); touffe(C, (-14.6, 93.6, -2.6), (4, 3, 3.4), 6, RO[:2]+OG[:1], 6)
    C.os("bois_g"); touffe(C, (33.5, 108.4, -2), (9.6, 5.4, 6), 18, RO[:3], 7); touffe(C, (26.6, 112.4, -2), (4.6, 3.2, 4), 8, RO[:3], 8); touffe(C, (41.5, 113, -2), (4.8, 2.8, 4), 8, JA, 9); touffe(C, (35.4, 101.6, -1), (3.4, 2.6, 3.4), 5, RO[1:2]+OG, 10); touffe(C, (10.6, 105.2, -2), (4.8, 3.0, 4), 8, JA+OG[:1], 11)
    C.os("tete"); touffe(C, (-3.8, 103.6, -2), (4.2, 3.4, 4), 9, RO[:3], 12); touffe(C, (2.2, 98.8, -1.4), (3.8, 2.6, 4.6), 7, RO[:3], 13)
    for l, x, y in (("d", -28.6, 104.5), ("g", 30., 103.)): C.os("lanterne_"+l); chaine(C, x, y-9.2, y-.4); lanterne(C, (x, y-12.6, 0), 4.6, 5.8)
# ------------------------------------------------------------------ le corps
RUNE_ = ((-5.5, 7.1), (5.6, 7.1), (5.6, -4.9), (1.1, -4.9), (1.1, -6.8), (-2.2, -6.8), (-2.2, -.8), (2.7, -.8), (2.7, 4.1), (-2.6, 4.1), (-2.6, .9))   # le trait, du bout de dehors au bout de dedans ; il commence par descendre a gauche
def torse(C):
    C.os("torse"); octo(C, (0, 68, 0), (25, 20, 16.6), None, BO2, 5, 5, haut=(1.06, 1.0), bas=(.86, .9)); octo(C, (0, 80, -.5), (17, 7, 13), None, BO2, 4, 4, haut=(.8, .9)); M = (BO, BO3, BO, BO2)
    for i, (x, y0, y1, z, w, a) in enumerate(((-10.4, 76.6, 58.0, 6.6, 5.0, 4), (-6.2, 79.0, 53.6, 8.0, 4.6, 2), (-2.2, 76.0, 47.6, 8.9, 4.4, 0), (2.2, 77.0, 46.0, 8.7, 4.4, 0), (6.2, 79.6, 54.4, 8.0, 4.6, -2), (10.4, 76.2, 57.4, 6.6, 5.0, -4))): bloc(C, (x, (y0+y1)/2, z), (w, y0-y1, 3.0), M[i % 4], (0, x*1.6, a), (1.06, .96))   # les planches de la poitrine
    bloc(C, (0, 48.4, 9.3), (4.2, 13.4, 2.6), BO3, None, (1.08, 1.1)); bloc(C, (0, 42.2, 9.1), (2.6, 4.4, 2.2), BO, None, (1.1, 1.1))
    for s in (-1, 1):   # deux grands copeaux en chevron, et les flancs
        bloc(C, (s*8.8, 73.6, 9.4), (9.6, 8.0, 2.6), BO3 if s > 0 else BO, (-4, s*12, s*24), (.9, .8)); bloc(C, (s*8.4, 65.2, 9.0), (7.6, 7.0, 2.2), BO if s > 0 else BO2, (-2, s*14, s*20), (.9, .84)); bloc(C, (s*12.6, 66, 1), (3.4, 17, 11.6), BO, (0, 0, -s*5), (1, .96)); bloc(C, (s*11.0, 54.6, 1.6), (3.6, 8.0, 9.6), BO2, (0, 0, -s*7))
    for x, y0, y1 in ((-8, 78, 56), (-3, 80, 50), (2.4, 79, 52), (7.6, 77, 55)): bloc(C, (x, (y0+y1)/2, -8.4), (4.8, y0-y1, 2.6), BO if x < 0 else BO2)
    C.os("rune"); n0 = len(C.R); q = lambda u, v: V3(u, 64.6+v, 11.6); L = [(-5.5, -2.0)]+list(RUNE_)
    for (u0, v0), (u1, v1) in zip(L, L[1:]): a, b = q(min(u0, u1)-.72, min(v0, v1)-.72), q(max(u0, u1)+.72, max(v0, v1)+.72); bloc(C, (a+b)/2, (*(b-a)[:2], 1.7), OR_, None, (.985, .8))
    brille(C, n0); C.os("torse"); bloc(C, (0, 64.4, 10.3), (13.6, 17.4, 1.2), BO2, None, (.98, .9))
def bassin(C):
    C.os("bassin"); octo(C, (0, 53.4, 0), (20, 10, 14), None, BO2, 4.4, 4, bas=(.9, .9)); [bloc(C, (s*5.6, 50.6, 6.6), (5.0, 9.6, 2.8), BO if s > 0 else BO3, (0, s*8, s*8), (1.1, 1)) for s in (-1, 1)]; [bloc(C, (x, 50.0, -7.0), (4.6, 9.4, 2.4), BO2 if x else BO) for x in (-5, 0, 5)]
def manteau(C):
    """Les epaules de feuilles : des rangs qui se recouvrent, de haut en bas ; une coulee d'or sur sa droite. Et la cape qui pend dans le dos."""
    r = np.random.default_rng(21)
    for s in (-1, 1):
        l = "g" if s > 0 else "d"; T = rot(0, 0, -s*19); o = V3(s*19.2, 73.4, -.4); w = lambda u, v, z=0.: o+T@V3(s*u, v, z); C.os("torse"); octo(C, w(0, 2.6), (25, 9, 21), T, RO[3], 7, 6, haut=(.56, .6)); octo(C, w(.6, -3.6), (27, 5, 23), T, RO[3], 7, 6)
        RA, HA = (3.6, 7.6, 11.0, 13.6, 15.2, 16.2, 16.8), (12.4, 11.0, 8.6, 5.4, 1.6, -2.4, -6.2); IN = (10, 24, 38, 52, 66, 78, 86)   # un toit de feuilles, penche vers le dehors : le rayon, la hauteur et la pente de chaque rang
        for i in range(7):
            n = (5, 8, 11, 13, 14, 15, 15)[i]; th = np.radians(IN[i])
            for j in range(n):
                az = -np.pi+2*np.pi*(j+.5*(i % 2)+.2)/n; c_, s_ = np.cos(az), np.sin(az); p = w(c_*RA[i], HA[i], s_*RA[i]*.86); N = un(T@V3(s*c_*np.sin(th), np.cos(th)+.08, s_*np.sin(th)))
                if p[0]*s < 7 or i > 4 and p[0]*s < 14 and abs(p[2]) < 8: continue
                dore_ = s < 0 and -21 < p[0]+.50*(p[1]-76) < -8 and abs(p[2]) > 1; C.os("torse"); m = (JA if dore_ else RO); k = 1+(int(r.integers(0, 4)) if i == 6 else 0)
                for q in range(k): feuille(C, p+V3(s*.3*q, -3.5*q, 0)+r.uniform(-.4, .4, 3), N if not q else un(N*V3(1, 0, 1)+V3(0, .1, 0)), r.uniform(6.2, 7.4), m[int(r.integers(3))], r.uniform(-8, 8))
    C.os("cape_a"); rangs = ((82, 7, 8.6), (76.4, 7, 8.8), (70.6, 6, 9.0), (64.8, 6, 9.2)); bas = ((59, 5, 9.4), (53, 4, 9.0), (47, 2, 9.0), (42.4, 1, 8.0))
    for o, L, z0 in (("cape_a", rangs, -10.6), ("cape_b", bas, -14.2)):
        C.os(o)
        for i, (y, n, h) in enumerate(L):
            for j in range(n): x = (j-(n-1)/2)*4.5+(1.1 if i % 2 else -.6); bloc(C, (x, y-h/2+1.6+r.uniform(-1.6, 1.0), z0-.9*i+.16*abs(x)+.5*(j % 2)), (4.3, h, 1.9), RO[int(r.integers(4))], (7, 0, -x*.5), (.97, .9))
    C.os("torse"); touffe(C, (0, 83.6, -8.6), (12, 2.4, 2.6), 9, RO[:3], 33); touffe(C, (9, 82.6, -7), (4, 2.6, 3), 5, OG+JA[:1], 34)
def bras(C, s):
    l = "g" if s > 0 else "d"; R = rot(0, 0, s*ABR); q = lambda d, x=0., z=0.: le_bras(s, d, x, z); C.os("bras_"+l); M = (BO, BO3, BO2)
    octo(C, q(3), (12, 14, 12.6), R, BO2, 3, 3); octo(C, q(14), (11.6, 20, 12.2), R, BO2, 3, 3, bas=(.94, .94))
    for i, (x, z, w, d, d0, d1) in enumerate(((5.6, 2.4, 2.6, 5.0, 4, 23), (5.4, -3.0, 2.6, 5.0, 7, 25), (1.6, 6.0, 5.0, 2.6, 6, 24), (-3.2, 5.6, 4.4, 2.6, 3, 21), (.4, -6.2, 5.4, 2.6, 4, 23), (-5.8, .4, 2.4, 6.4, 8, 24))): bloc(C, q((d0+d1)/2, x, z), (w, d1-d0, d), M[i % 3], R, (1.04, 1.04))
    C.os("avant_"+l); octo(C, q(25.6), (13.6, 6.2, 14.2), R, BO, 3.6, 3.8, haut=(.9, .9), bas=(.96, .96)); octo(C, q(29.4, .2), (15.2, 3.4, 15.6), R, BO3, 4, 4.2, haut=(.95, .95)); octo(C, q(37), (12.8, 15, 13.4), R, BO2, 3.4, 3.6, bas=(.94, .94))
    for i, (x, z, w, d, d0, d1) in enumerate(((6.4, 1.6, 2.4, 5.8, 30, 44), (1.0, 6.6, 5.6, 2.4, 31, 43), (-4.2, 6.0, 3.8, 2.4, 30, 45), (0, -6.8, 6.6, 2.4, 31, 44), (-6.4, -1, 2.2, 6.6, 31, 43))): bloc(C, q((d0+d1)/2, x, z), (w, d1-d0, d), M[(i+1) % 3], R, (1.02, 1.02))
    # une guirlande de feuilles autour du poignet
    r = np.random.default_rng(40+s)
    for i in range(13): a = i*.52-1.6; d = 32+6.5*np.sin(i*.9+s)+r.uniform(-1, 1); x, z = np.cos(a)*8.4, np.sin(a)*8.8; feuille(C, q(d, x, z), R@V3(s*np.cos(a), .25, np.sin(a)), r.uniform(4.2, 5.4), (JA+OG[:1] if i % 5 else RO)[int(r.integers(3))], r.uniform(-20, 20))
    C.os("main_"+l); octo(C, q(45.4), (10.6, 4, 11.4), R, BO2, 3, 3); bloc(C, q(49.6, 1.2), (9.6, 9.8, 13.6), BO, R, (.94, .92)); bloc(C, q(49.4, 6.2), (2.0, 8.4, 11.4), BO3, R, (.84, .9)); [bloc(C, q(53.6, 5.6, z_), (2.4, 3.2, 3.9), BO3, R, (.92, .92)) for z_ in (-4.7, 0, 4.7)]
    C.os("doigts_"+l); [bloc(C, q(57.4, 3.3, z_), (4.6, 7.2, 4.2), BO if i % 2 else BO3, R, (1.05, 1.02)) for i, z_ in enumerate((-4.7, 0, 4.7))]
    C.os("bouts_"+l); [bloc(C, q(63.4, 3.1, z_), (4.1, 7.0, 3.9), BO3 if i % 2 else BO, R, (1.12, 1.08)) for i, z_ in enumerate((-4.7, 0, 4.7))]
    C.os("pouce_"+l); bloc(C, q(50.2, -3.6, 7.0), (4.2, 8.8, 4.0), BO3, R@rot(0, 0, s*10), (1.05, 1.02))
def jambe(C, s):
    l = "g" if s > 0 else "d"; M = (BO, BO3, BO2); H, G, A = [V3(*OSC[k+"_"+l][1]) for k in ("cuisse", "tibia", "pied")]; r = np.random.default_rng(50+s)
    def planches(a, b, L, w0, w1, n, dec=0):   # un tronc : des planches tout autour, de longueurs inegales
        R = vers(b-a); R = R if R[2, 2] > 0 else R@rot(0, 180, 0); h = np.linalg.norm(b-a); octo(C, (a+b)/2, (w1[0]-1.6, h+2, w1[1]-1.6), R, BO4, (w1[0]-2)*.27, (w1[1]-2)*.27, bas=((w0[0]-1.6)/(w1[0]-1.6),)*2)
        for i in range(n):
            t = 2*np.pi*(i+dec)/n; c0, c1 = V3(np.cos(t)*w0[0]/2, 0, np.sin(t)*w0[1]/2), V3(np.cos(t)*w1[0]/2, 0, np.sin(t)*w1[1]/2); f0, f1 = r.uniform(-.02, .16), r.uniform(.84, 1.06); p0, p1 = a+R@(c0+(c1-c0)*f0)+(b-a)*f0, a+R@(c0+(c1-c0)*f1)+(b-a)*f1; v = un(p1-p0); N = un(R@V3(np.cos(t)/w1[0], 0, np.sin(t)/w1[1])); N = un(N-v*(N@v)); T = np.cross(v, N); wa, wb = np.pi*(w0[0]+w0[1])/2/n*1.1, np.pi*(w1[0]+w1[1])/2/n*1.1
            hexa(C, lambda x, y, z: (p1 if y < 0 else p0)+T*(x*(wb if y < 0 else wa)/2)+N*(z*1.3+.5+.5*(i % 2)), M[i % 3])
    C.os("cuisse_"+l); planches(H+V3(0, 2, 0), G, 0, (12, 12.4), (13.4, 14.4), 9); bloc(C, (H+G)/2+V3(s*.8, 7.4, 7.0), (9.6, 7.6, 3.2), BO3, (-4, s*4, s*13), (.9, .8))
    for i, (x, y, z_) in enumerate(((7.4, 1.5, 3), (8.6, -3.6, .6), (9.8, -8.6, 3.0), (10.6, -13.6, -.6))): touffe(C, H+V3(s*x, y, z_), (2.6, 3.2, 3.4), 5, (JA+OG)[:4] if i < 2 else RO[:3], 60+i+10*s, 4.8)
    C.os("tibia_"+l); octo(C, G+V3(0, 1.0, .6), (15.4, 6.0, 16.2), (0, 0, s*12), BO3, 3.6, 4, haut=(.93, .93), bas=(.97, .97)); planches(G+V3(0, -1, 0), A+V3(0, -3, 0), 0, (13.4, 14), (22, 22), 11, .5)
    for i, (x, y, z_) in enumerate(((8.4, 24, 2), (11.4, 17, -1))): touffe(C, V3(G[0]+s*(x-3), y+4, z_), (2.6, 3.4, 3.4), 5, (RO[:3], JA+OG)[i % 2], 80+i+10*s, 4.8)
    touffe(C, (G[0]-s*7.4, 22, 5), (2.4, 2.8, 2.6), 4, (JA+OG)[:4], 90+s, 4.6)
    # le pied : des racines en marches, tout autour
    C.os("pied_"+l); c = V3(A[0]+s*.6, 0, .6); octo(C, c+V3(0, 6, 0), (20, 12, 20), None, BO4, 5, 5, haut=(.84, .84))
    for i in range(10):
        t = 2*np.pi*(i+.25)/10; d = V3(np.cos(t), 0, np.sin(t)); lo = 1+.16*np.cos(t-(0 if s > 0 else np.pi)); R = rot(0, np.degrees(np.arctan2(d[0], d[2])), 0); m = M[i % 3]
        bloc(C, c+d*(15.6*lo), (7.4+r.uniform(-.6, .8), 0, 0) if 0 else (7.6, 7.4+r.uniform(-1.2, 1.4), 7.4), m, R, (.86, .74), (0, -.6)) if 0 else None
        h = 6.6+r.uniform(-1., 1.4); bloc(C, c+d*(15.4*lo)+V3(0, h/2, 0), (7.8, h, 8.0), BO3 if i % 2 else BO, R, (.86, .72), (0, -.8)); h2 = 12+r.uniform(-1.4, 1.6); bloc(C, c+d*(11.2*lo)+V3(0, h2/2, 0), (7.2, h2, 5.4), M[(i+1) % 3], R, (.88, .78), (0, -.7)); i % 2 or bloc(C, c+d*(8.8*lo)+V3(0, 8.6, 0), (6.0, 17.2, 4.4), M[(i+2) % 3], R, (.86, .8), (0, -.8))
        if i in ((1, 2, 4) if s > 0 else (1, 3, 4)): bloc(C, c+d*(20.6*lo)+V3(0, 2.0, 0), (6.4, 4.0, 5.6), BO3, R, (.84, .7), (0, -.6))
    touffe(C, c+V3(s*12.6, 11, -5), (3.4, 4.0, 3.6), 7, RO[:3], 100+s, 4.8); touffe(C, c+V3(s*15.6, 6, -8), (2.8, 2.6, 2.6), 4, JA+OG, 104+s, 4.6); s > 0 or touffe(C, c+V3(12.8, 8.6, 7.4), (3.2, 3.6, 3), 6, RO[:2]+OG[:1], 108, 4.8)
# ------------------------------------------------------------------ le baton : y+ vers la crosse, le milieu de la prise en o
CROSSE = ((0, 25.5), (-10.6, 34.4), (-10.6, 43.2), (-4.8, 49.4), (3.6, 49.4), (9.4, 43.6), (9.4, 36.6), (5.2, 31.2))
def baton(C, o=(0, 0, 0), lampe=None):
    o = V3(*o); q = lambda x, y, z=0.: o+V3(x, y, z); octo(C, q(0, -15.5), (7.0, 81, 7.0), None, BO, 1.7, 1.7, haut=(.94, .94)); [bloc(C, q(x, (y0+y1)/2, z_), (w, y1-y0, d), m, None, (1, 1)) for x, z_, w, d, y0, y1, m in ((1.6, 3.2, 2.4, 1.2, -50, -14, BO3), (-1.9, 3.1, 2.0, 1.2, -36, 6, BO2), (3.3, .4, 1.1, 2.6, -48, -6, BO2), (-3.3, -.6, 1.1, 2.8, -54, -20, BO3), (.4, -3.3, 3.0, 1.1, -44, 2, BO3))]
    octo(C, q(0, 12.4), (9.0, 2.6, 9.0), None, BO3, 2.2, 2.2); octo(C, q(0, 9.4), (8.4, 2.0, 8.4), None, BO2, 2, 2); octo(C, q(0, -12.4), (8.8, 2.4, 8.8), None, BO3, 2.2, 2.2)
    for i in range(len(CROSSE)-1): poutre(C, q(*CROSSE[i]), q(*CROSSE[i+1]), 6.6, 6.4 if i < 6 else 6.0, (BO3, BO, BO3, BO)[i % 4], 0, .96, .30)
    for i, (x, y, z_, m) in enumerate(((-4.6, 22.6, 2.0, JA), (-3.4, 19.4, 2.8, RO), (4.4, 18.2, 1.6, RO), (1.0, 15.6, 4.2, JA), (-3.6, 13.8, 2.6, RO), (3.8, -20, 2.2, JA), (4.4, -25, .6, RO), (-2.8, -27.6, 3.6, JA), (-4.2, -31.4, 1.2, JA), (4.2, -37, 1.6, OG), (3.2, -44.6, 3.0, RO), (-3.6, -48, 2.8, RO))): touffe(C, q(x, y, z_), (1.5, 1.7, 1.5), 3, m, 120+i, 4.6)
def lampe(C, o): lanterne(C, V3(*o)+(-1, 38.6, 0), 6.0, 6.6); chaine(C, o[0]-1, o[1]+42.4, o[1]+47.2, o[2])
def colosse(avec=True, res=3.0):
    C = Geant("ancetre", OSC); C.res = res; tete(C); bois(C); torse(C); bassin(C); [(bras(C, s), jambe(C, s)) for s in (-1, 1)]; manteau(C)
    if avec: C.os("pioche"); o = OSC["pioche"][1]; baton(C, o); C.os("lanterne_b"); lampe(C, o)
    return C
# ------------------------------------------------------------------ ses enfants : le rejeton (il marche et saute), la souche (deux poings enormes), la biche d'ecorce (elle charge). Leurs gestes : client/SylvestreRenderer
def yeux_(C, L, z, h=1.7, tour=0.):
    for x, y, w, a in L: bloc(C, (x, y, z-.5), (w+1.2, h+1.2, 1.0), uni((38, 22, 18)), (0, tour, a)); n0 = len(C.R); bloc(C, (x, y, z+.05), (w, h, 1.0), lambda S: base(S, (255, 168, 16))+np.array((0, 74, 120))*np.clip(1-np.hypot(S.a/max(S.w*.4, .5), (S.b-S.h/2)/.7), 0, 1)[..., None], (0, tour, a), sans="r"); brille(C, n0)
OSR = {"corps": (None, (0, 13, 0)), "houppe": ("corps", (0, 31, 0)), **{k+"_"+l: v for l, s in (("d", -1), ("g", 1)) for k, v in {"bras": ("corps", (s*7.4, 23, .5)), "main": ("bras_"+l, (s*14.5, 15.5, 2)), "cuisse": ("corps", (s*3.8, 12, 0)), "pied": ("cuisse_"+l, (s*5.8, 5.4, .6))}.items()}}
def rejeton(gentil=False):
    C = Geant("rejeton", OSR); C.os("corps"); octo(C, (0, 22, 0), (13.4, 19, 11.4), None, BO2, 2.6, 2.6, haut=(1.04, 1.04)); z = 5.6
    for i, (x, y0, y1) in enumerate(((-5.2, 13, 32.4), (-1.9, 11, 33.6), (1.7, 11.6, 32.8), (5.1, 13.4, 33.8))): bloc(C, (x, (y0+y1)/2, -5.2), (3.5, y1-y0, 2.0), (BO, BO3, BO, BO2)[i])
    for s in (-1, 1): bloc(C, (s*6.5, 22, .2), (2.0, 17.6, 8.6), BO if s > 0 else BO3, (0, 0, -s*2)); bloc(C, (s*3.6, 29.6 if gentil else 28.6, z+.4), (6.6, 2.5, 2.8), BO3, (0, s*6, -s*11 if gentil else s*15), (.95, .85)); bloc(C, (s*4.4, 31.2, z-.5), (4.6, 3.6, 2.0), BO); bloc(C, (s*5.0, 22.6, z-.3), (2.8, 4.8, 2.2), BO)
    yeux_(C, [(s*3.2, 26.0, 2.9, -s*7 if gentil else s*8) for s in (-1, 1)], z); bloc(C, (0, 27.4, z+.3), (2.2, 9.0, 2.2), BO3, None, (.9, .8))
    for x, y0, y1, w in ((-3.9, 14.6, 23.8, 2.5), (-1.3, 11.4, 22.8, 2.5), (1.3, 12.6, 22.8, 2.5), (3.9, 15.6, 23.8, 2.5)): bloc(C, (x, (y0+y1)/2, z+1.0), (w, y1-y0, 2.3), BO3 if abs(x) > 2 else BO, None, (.9, .94))
    bloc(C, (0, 12.2, 0), (10, 3.4, 9), BO2); [touffe(C, (s*4, 12.6, 3.6), (2.4, 1.6, 2), 3, (RO[:2], JA)[s > 0], 200+s, 3.6) for s in (-1, 1)]
    C.os("houppe"); branche(C, [(-4, 30, 0), (-9.6, 32, 0), (-12.4, 36.6, 0)], 3.0, 2.0); branche(C, [(-2, 32, -1), (-4.4, 39, -1)], 3.0, 2.2); branche(C, [(2.6, 32, -1), (6, 37.6, -1), (9.4, 40.6, -1)], 3.0, 2.0); branche(C, [(5, 30, 0), (11.4, 32.6, 0)], 2.8, 2.0)
    for i, (c, r3, n, m) in enumerate((((-5.6, 42.4, -1), (4.6, 3.6, 4.4), 10, RO[:3]), ((-13.4, 38.6, 0), (3.2, 2.6, 3), 6, JA), ((1.2, 38.4, -1), (3, 2.8, 3), 6, RO[:3]), ((9.8, 43.2, -1), (4.4, 3.4, 4), 9, JA+OG[:1]), ((13.4, 34.6, 0), (3.2, 2.6, 3), 6, RO[:3]))): touffe(C, c, r3, n, m, 210+i, 3.7)
    for s in (-1, 1):
        l = "g" if s > 0 else "d"; C.os("bras_"+l); poutre(C, (s*6.6, 23.4, .4), (s*11.6, 18.4, .8), 3.7, 3.5, BO); poutre(C, (s*11.6, 18.4, .8), (s*14.5, 15.0, 2), 3.5, 3.9, BO3); touffe(C, (s*9, 21.8, -1), (1.6, 1.4, 1.6), 2, JA if s < 0 else RO, 220+s, 3.2)
        C.os("main_"+l); bloc(C, (s*15.6, 13.6, 2.8), (5.4, 5.4, 5.8), BO, (0, 0, s*18)); [(poutre(C, (s*(16.6+dx), 12, 3.4+dz), (s*(18.2+dx), 8.4, 4.6+dz), 2.0, 1.9, BO3), poutre(C, (s*(18.2+dx), 8.4, 4.6+dz), (s*(16.8+dx), 5.6, 6.2+dz), 1.9, 1.3, BO)) for dx, dz in ((-.4, -2.2), (.4, 0), (-.2, 2.2))]; poutre(C, (s*13.4, 13, 4.4), (s*12.0, 9.6, 6.4), 1.9, 1.4, BO3)
        C.os("cuisse_"+l); poutre(C, (s*3.6, 12.6, 0), (s*5.8, 5.6, .6), 5.4, 5.0, BO2); bloc(C, (s*5.2, 9.0, 2.4), (4.2, 5.6, 1.8), BO3, (0, 0, s*16)); touffe(C, (s*6.8, 9.6, 1.4), (1.4, 1.8, 1.6), 3, (RO, JA)[s > 0], 230+s, 3.2)
        C.os("pied_"+l); bloc(C, (s*6.2, 3.0, .2), (7.0, 6.0, 7.0), BO2, None, (.84, .84)); [bloc(C, (s*6.2+x, 1.7, 4.6), (2.3, 3.4, 4.6), BO3 if i % 2 else BO, None, (.88, .76), (0, -.4)) for i, x in enumerate((-2.4, 0, 2.4))]; bloc(C, (s*6.2, 1.6, -3.6), (4.6, 3.2, 2.6), BO, None, (.86, .8))
    return C
OSS = {"corps": (None, (0, 17, 0)), "face": ("corps", (0, 24, 9)), **{k+"_"+l: v for l, s in (("d", -1), ("g", 1)) for k, v in {"bras": ("corps", (s*12, 34, 0)), "poing": ("bras_"+l, (s*25, 16.5, 4)), "jambe": ("corps", (s*7.4, 13, -4))}.items()}}
def souche(gentil=False):
    C = Geant("souche", OSS); C.os("corps"); octo(C, (0, 26, -1), (24, 26, 20), None, BO2, 5, 5, haut=(.94, .9), bas=(.8, .84)); octo(C, (0, 39, -3), (20, 8, 16), None, BO2, 4, 4, haut=(.7, .7))
    for i, x in enumerate((-9, -4.6, 0, 4.6, 9)): bloc(C, (x, 25+(i % 2)*1.6, -11.0), (4.9, 25-abs(x)*.6, 2.4), (BO, BO3, BO2)[i % 3], (-4, 0, 0))
    for s in (-1, 1): bloc(C, (s*11.6, 26, 0), (3.0, 20, 13), BO if s > 0 else BO3, (0, 0, s*3)); bloc(C, (s*8.6, 18, 7.6), (5.0, 9, 3.4), BO2, (0, s*18, 0))
    C.os("face"); octo(C, (0, 25, 6.4), (16, 20, 8), None, BO2, 2.8, 2.4); z = 10.6
    for s in (-1, 1): bloc(C, (s*4.4, 33.6 if gentil else 32.2, z+.4), (8.4, 3.0, 3.2), BO3, (0, s*6, -s*9 if gentil else s*13), (.96, .84)); bloc(C, (s*5.0, 35.2, z-.6), (6.0, 3.4, 2.6), BO, (0, s*8, s*8)); bloc(C, (s*7.2, 25, z-1.4), (2.6, 9, 3.4), BO)
    yeux_(C, [(s*3.9, 28.8, 5.4, -s*5 if gentil else s*9) for s in (-1, 1)]+[(0, 28.1, 3.6, 0)], z, 2.0); bloc(C, (0, 32.6, z+.6), (2.6, 6.4, 2.8), BO3, None, (.9, .8)); poutre(C, (0, 35, z-.6), (-3.2, 44.6, 2), 4.0, 5.4, BO3); poutre(C, (-3.2, 44.6, 2), (-4.6, 48.6, -6), 5.4, 4.2, BO)
    for x, y0, y1, w in ((-6.1, 16.6, 26.6, 2.7), (-3.5, 12.6, 26.0, 2.7), (-.6, 8.4, 25.6, 3.0), (2.5, 11.4, 25.8, 2.8), (5.5, 15.4, 26.6, 2.8)): bloc(C, (x, (y0+y1)/2, z+.9), (w, y1-y0, 2.8), (BO3, BO)[int(x*2) % 2], None, (.92, .95))
    C.os("corps"); r = np.random.default_rng(240)
    for i in range(5):   # la criniere
        for j in range(9+i):
            t = np.pi*(j+.5*(i % 2)+.25)/(9+i); x, zz = np.cos(t)*(10+4.4*i), -np.sin(t)*(11.5+1.1*i)+2.0-.3*i; y = 45.0-4.4*i-abs(np.cos(t))*.5*i+r.uniform(-.6, .6); feuille(C, (x, y, zz), (np.cos(t), .9-.16*i, -np.sin(t)), r.uniform(6.4, 7.6), (JA if (x > 5 and x < 14 or x < -15) and i % 4 else RO)[int(r.integers(3))], r.uniform(-9, 9))
    for i, (c, r3, n, m) in enumerate((((-15, 48, -2), (5, 3.4, 4), 9, RO[:3]), ((-4, 51, -4), (4.4, 3, 4), 8, JA), ((8, 49.4, -3), (4.4, 3.2, 4), 8, RO[:3]), ((17, 48.4, -2), (5, 3.4, 4), 9, RO[:3]))): touffe(C, c, r3, n, m, 250+i, 5.0)
    [branche(C, L, 3.4, 2.4) for L in ([(-7, 42, -1), (-12, 46, -2)], [(5, 42, -2), (8, 47, -3)], [(10, 41, -1), (16, 46, -2)])]
    for s in (-1, 1):
        l = "g" if s > 0 else "d"; C.os("bras_"+l); poutre(C, (s*11, 36, -.6), (s*20.6, 29.4, .6), 11.6, 12.6, BO2); poutre(C, (s*20.6, 29.4, .6), (s*25, 18, 3.4), 12.0, 13.0, BO2); R = rot(0, 0, s*20)
        for i, (x, z_, w) in enumerate(((5.6, 3, 2.6), (1.6, 6.4, 4.6), (-3.4, 5.6, 4.0), (2, -5.6, 5.6))): bloc(C, V3(s*22.4, 25.4, 1.8)+R@V3(s*x, 0, z_), (w if abs(z_) > 4 else 2.4, 15.6, 2.4 if abs(z_) > 4 else 6.4), (BO, BO3, BO)[i % 3], R)
        bloc(C, V3(s*25.2, 17.6, 3.6), (18, 4.6, 17.4), BO3, R, (.92, .92))
        for i in range(8):   # des feuilles sur l'epaule et le long du bras, comme une mousse qui pend
            f = i/7; c = V3(s*(12+9.5*min(1, f*1.6)+4*max(0, f-.62)*2.6), 37-7.5*min(1, f*1.6)-10*max(0, f-.62)*2.6, .4+2*f); N0 = un(V3(s*(.45+.5*f), .95-.75*f, 0))
            for k in range(3): z_ = (k-1)*5.0+2.4*(i % 2)-1.2; feuille(C, c+N0*7.4+V3(0, 0, z_), N0+V3(0, 0, .09*z_), r.uniform(6.0, 7.2), (RO if (i+k) % 5 else JA)[int(r.integers(3))], r.uniform(-9, 9))
        touffe(C, (s*31.6, 17, 3), (2.6, 3.4, 4), 6, JA+RO[:1] if s > 0 else RO[:3], 262+s, 5.0)
        C.os("poing_"+l); bloc(C, (s*26.4, 10.6, 4.4), (17, 10.4, 16), BO2, (0, 0, s*4), (.94, .94))
        for i, z_ in enumerate((-2.6, 2.2, 7.0, 11.6)): bloc(C, (s*(29.4-.5*abs(i-1)), 6.2, z_), (8.6, 12.4, 4.5), BO3 if i % 2 else BO, (0, 0, s*5), (.8, .96), (-s*.9, 0))
        bloc(C, (s*18.6, 9.0, 11.0), (5.2, 6.0, 7.0), BO3, (0, -s*20, 0)); bloc(C, (s*19.0, 4.0, 13.6), (4.4, 8.0, 4.6), BO, (0, -s*20, 0), (1, .9))
        C.os("jambe_"+l); poutre(C, (s*6.6, 14.6, -4.6), (s*8.4, 5, -4), 9.4, 9.0, BO2); bloc(C, (s*8.4, 3.2, -3.4), (11.4, 6.4, 11.4), BO, None, (.86, .84)); [bloc(C, (s*8.4+x, 2.0, 3.0), (3.4, 4.0, 4.6), BO3 if i % 2 else BO, None, (.9, .78), (0, -.4)) for i, x in enumerate((-3.6, 0, 3.6))]
    return C
OSB = {"corps": (None, (0, 24, 0)), "cou": ("corps", (0, 27, 11)), "tete": ("cou", (0, 33, 17)), "queue": ("corps", (0, 27, -14)), **{k+"_"+l: v for l, s, z in (("ad", -1, 9), ("ag", 1, 9), ("pd", -1, -11), ("pg", 1, -11)) for k, v in {"haut": ("corps", (s*4.6, 25, z)), "bas": ("haut_"+l, (s*6.2, 14.4, z+(1.6 if z > 0 else -4.4)))}.items()}}
def biche(gentil=False):
    C = Geant("biche", OSB); C.os("corps"); octo(C, (0, 25.4, 8), (11.6, 11.6, 11), None, BO2, 2.6, 2.6); octo(C, (0, 25.4, -2.4), (9.2, 8.8, 13), None, BO2, 2.2, 2.2); octo(C, (0, 25.6, -11), (10.8, 10.6, 9), None, BO2, 2.4, 2.4)
    for i, (x, y, z0, z1, w) in enumerate(((-2.6, 30.6, -13, 4, 3.4), (1.4, 31.2, -9, 11, 3.2), (4.2, 29.6, -14, 1, 2.8))): bloc(C, (x, y, (z0+z1)/2), (w, 2.0, z1-z0), (BO3, BO, BO)[i], (0, 0, -x*5))
    for s in (-1, 1): bloc(C, (s*5.4, 25.6, 7.6), (2.2, 9.6, 9.0), BO3 if s > 0 else BO, (0, 0, s*3)); bloc(C, (s*4.6, 25.2, -2.4), (1.8, 6.0, 12), BO); bloc(C, (s*5.0, 26.2, -11), (2.2, 8.6, 7.6), BO)
    touffe(C, (.6, 32.4, -4), (3.2, 1.6, 5), 8, JA+OG[:1], 300, 4.2); touffe(C, (-2, 32, 4), (2.4, 1.4, 2.6), 4, RO[:3], 301, 4.0)
    C.os("cou"); poutre(C, (0, 27.4, 10), (0, 34, 17), 7.4, 6.2, BO2); bloc(C, (0, 31.6, 11.6), (3.6, 10, 2.4), BO3, (46, 0, 0)); bloc(C, (0, 28.4, 15.4), (4.0, 8, 2.2), BO, (46, 0, 0))
    C.os("tete"); octo(C, (0, 34.6, 19.4), (9.4, 9.4, 8.6), (12, 0, 0), BO2, 2, 2); bloc(C, (0, 31.0, 24.2), (5.4, 6.2, 7.0), BO, (24, 0, 0), (.9, .8)); bloc(C, (0, 35.4, 24.0), (2.6, 8.6, 2.2), BO3, (24, 0, 0), (.8, .9)); bloc(C, (0, 30.2, 27.4), (3.4, 2.6, 1.8), BO3, (24, 0, 0))
    for s in (-1, 1): bloc(C, (s*3.3, 38.2 if gentil else 37.8, 22.6), (5.2, 2.0, 3.4), BO3, (20, s*16, -s*6 if gentil else s*20)); yeux_(C, [(s*3.0, 34.9, 3.2, -s*8 if gentil else s*18)], 23.9, 2.3, s*16); bloc(C, (s*5.6, 37.4, 17.4), (2.0, 6.4, 3.0), BO, (-30, 0, -s*34), (.5, .7)); bloc(C, (s*4.4, 31.6, 20.6), (2.0, 5.0, 5.0), BO, (14, 0, 0))
    for s in (-1, 1):   # la ramure file vers l'arriere
        branche(C, [(s*2.4, 39, 17), (s*4.4, 45, 13), (s*5.6, 47.6, 4), (s*6.4, 52, -4)], 3.0, 2.0); [touffe(C, c, r3, n, RO[:3], 310+i+5*s, 4.6) for i, (c, r3, n) in enumerate((((s*4.6, 46.4, 11.4), (2.6, 2.8, 3.4), 6), ((s*6.0, 50, 3.4), (3.0, 3.0, 4.4), 9), ((s*7.0, 54, -5.4), (3.2, 2.8, 4.4), 9), ((s*3.6, 43.4, 16.4), (2.2, 2.4, 2.4), 5)))]
    C.os("queue"); branche(C, [(0, 28, -14), (1, 32.4, -19), (1.4, 33.4, -24)], 3.2, 2.0); touffe(C, (.6, 36, -20.6), (2.6, 2.6, 3), 6, JA, 330, 4.2); touffe(C, (1.6, 34.6, -26), (2.8, 2.8, 3), 7, RO[:3], 331, 4.2)
    for l, s, z in (("ad", -1, 9), ("ag", 1, 9), ("pd", -1, -11), ("pg", 1, -11)):
        zb = z+(1.6 if z > 0 else -4.4); C.os("haut_"+l); poutre(C, (s*4.4, 26.6, z), (s*6.2, 14.6, zb), 5.6, 4.2, BO); bloc(C, (s*6.0, 21.6, z+(1.6 if z > 0 else -1.0)), (2.4, 9.4, 4.6), BO3, (10 if z < 0 else -6, 0, s*9)); touffe(C, (s*7.4, 21, z), (1.0, 2.2, 1.8), 3, JA if z*s > 0 else JA+OG, 340+int(z)+s, 3.6)
        C.os("bas_"+l); ze = z+(.2 if z > 0 else 1.4); poutre(C, (s*6.2, 15, zb), (s*7.2, 1.6, ze), 4.0, 3.0, BO3, 0, 1., .3); bloc(C, (s*6.2, 14.6, zb), (4.9, 4.0, 4.9), BO, (0, 0, s*5)); z < 0 and touffe(C, (s*7.6, 10.6, zb+1), (.9, 1.8, 1.6), 3, JA, 350+s, 3.4)
    return C
def racine():
    """Une racine qui jaillit : elle sort, se tord, retombe en griffe ; des fils de seve doree, des eclats de terre."""
    C = Geant("racine", SEUL); C.os("corps"); r = np.random.default_rng(7)
    for k, (a0, L, h, w) in enumerate(((0, 30, 24, 6.4), (30, 22, 15, 5.0), (-34, 24, 17, 5.2), (150, 15, 9, 4.4), (-120, 16, 8, 4.2), (78, 14, 6, 3.8))):
        R = rot(0, a0, 0); P = [R@V3(r.uniform(-1.6, 1.6)*(u > 0), h*np.sin(min(1, u*1.25)*np.pi*.62)-(2 if u == 0 else 0), L*(u-.18)+r.uniform(-1, 1)) for u in (0, .22, .44, .66, .84, 1.)]; branche(C, P, w, w*.36)
        n0 = len(C.R); [poutre(C, P[i]+V3(0, w*(.5-.06*i), 0), P[i+1]+V3(0, w*(.5-.06*(i+1)), 0), w*.26, w*.20, OR_) for i in range(3)]; brille(C, n0)
    for i in range(12): a, d = r.uniform(0, 6.28), r.uniform(4, 15); bloc(C, (np.cos(a)*d, r.uniform(0, 1.6), np.sin(a)*d), tuple(r.uniform(2.6, 5.4, 3)), (BO4, BO2)[i % 2], tuple(r.uniform(-30, 30, 3)), (.86, .86))
    return C
def volee():
    """Une feuille qui vole."""
    C = Geant("feuille_vol", SEUL); C.os("corps"); feuille(C, (0, 0, 0), (0, 0, 1), 7, RO[2], 0, .26); return C
if __name__ == "__main__" and "--vue" in sys.argv:
    C = colosse(False); PC = Geant("baton", SEUL); PC.os("corps"); PC.res = 3.; baton(PC); lampe(PC, (0, 0, 0)); [x.ombre_(.55) for x in (C, PC)]; [x.range_(1024 if x is C else 512) for x in (C, PC)]; print("facettes", len(C.Q), len(PC.Q), "atlas", C.atlas.shape, PC.atlas.shape)
    S = Image.new("RGB", (2800, 800)); [S.paste(image([(C, (0, 0, 0)), (PC, (-46, 56, 12))], 700, 800, a, 4., (x, 56, 0), ht=132), (700*i, 0)) for i, (a, x) in enumerate(((0, -3), (-25, -3), (-90, 2), (180, -3)))]; S.save("/tmp/roi/col.png"); image([(C, (0, 0, 0))], 900, 900, -14, 4, (0, 84, 0), ht=58).save("/tmp/roi/col2.png")
if __name__ == "__main__" and "--enfants" in sys.argv:
    S = Image.new("RGB", (2400, 1100)); L = [rejeton(), souche(), biche(), racine()]; [x.ombre_(.5) for x in L]; [x.range_(512) for x in L]; print([(len(x.Q), x.atlas.shape) for x in L])
    for i, x in enumerate(L):
        for j, a in enumerate((-24, 150)): S.paste(image([(x, (0, 0, 0))], 600, 550, a, 8, (0, 24, 0), ht=66), (600*i, 550*j))
    S.save("/tmp/roi/enf.png")
